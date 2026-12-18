from functools import wraps

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import F, Q, Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from decimal import Decimal, InvalidOperation
from django.contrib.auth import get_user_model
from .forms import CropPostForm
from .models import CropPost, Order

def farmer_required(view):
    @wraps(view)
    def wrapper(request, *args, **kwargs):
        if request.user.role != "farmer":
            messages.error(request, "Only farmers can do that.")
            return redirect("home")
        return view(request, *args, **kwargs)
    return login_required(wrapper)

def feed(request):
    posts = CropPost.objects.filter(quantity_kg__gt=0).order_by("-id")
    

    q = request.GET.get('q', '').strip()
    district = request.GET.get('district', '').strip()
    max_price = request.GET.get('max_price', '').strip()

    if q:
        posts = posts.filter(crop_name__icontains=q)
    if district:
        posts = posts.filter(district__icontains=district)
    if max_price:
        try:
            posts = posts.filter(price_per_kg__lte=Decimal(max_price))
        except InvalidOperation:
            pass

    return render(request, 'listings/feed.html', {
        'posts': posts, 'q': q, 'district': district, 'max_price': max_price,
    })


@login_required
def create_post(request):
    if request.user.role != 'farmer':
        return redirect('home')
    if request.method == 'POST':
        form = CropPostForm(request.POST, request.FILES)
        if form.is_valid():
            post = form.save(commit=False)
            post.farmer = request.user
            post.save()
            return redirect('home')
    else:
        form = CropPostForm()
    return render(request, 'listings/create_post.html', {'form': form})


def post_detail(request, pk):
    post = get_object_or_404(CropPost.objects.select_related('farmer'), pk=pk)
    return render(request, 'listings/post_detail.html', {'post': post})

@login_required
@require_POST
def place_order(request, pk):
    post = get_object_or_404(CropPost, pk=pk)
    if request.user.role != "buyer":
        messages.error(request, "Only buyers can place orders.")
        return redirect("post_detail", pk=pk)
    try:
        qty = int(request.POST.get("quantity", 0))
    except ValueError:
        qty = 0
    if qty < 1:
        messages.error(request, "Enter a valid quantity.")
        return redirect("post_detail", pk=pk)

    with transaction.atomic():
        updated = CropPost.objects.filter(pk=pk, quantity_kg__gte=qty).update(
            quantity_kg=F("quantity_kg") - qty
        )
        if not updated:
            post.refresh_from_db()
            if post.quantity_kg == 0:
                messages.error(request, "Sorry, this crop was just sold out.")
            else:
                messages.error(request, f"Only {post.quantity_kg} kg left now.")
            return redirect("post_detail", pk=pk)
        Order.objects.create(post=post, buyer=request.user, quantity=qty)

    messages.success(request, f"Order placed for {qty} kg. Chat with the farmer to arrange pickup.")
    return redirect("post_detail", pk=pk)

@farmer_required
def my_listings(request):
    posts = (CropPost.objects.filter(farmer=request.user)
             .annotate(pending_kg=Sum("orders__quantity", filter=Q(orders__status="pending")))
             .order_by("-id"))
    total_kg = sum(p.quantity_kg for p in posts)
    return render(request, "listings/my_listings.html", {"posts": posts, "total_kg": total_kg})

@farmer_required
def edit_post(request, pk):
    post = get_object_or_404(CropPost, pk=pk, farmer=request.user)
    form = CropPostForm(request.POST or None, request.FILES or None, instance=post)
    if request.method == "POST" and form.is_valid():
        form.save()
        messages.success(request, "Listing updated.")
        return redirect("my_listings")
    return render(request, "listings/edit_post.html", {"form": form, "post": post})


@farmer_required
@require_POST
def delete_post(request, pk):
    get_object_or_404(CropPost, pk=pk, farmer=request.user).delete()
    messages.success(request, "Listing deleted.")
    return redirect("my_listings")

@login_required
@require_POST
def cancel_order(request, order_id):
    order = get_object_or_404(
        Order, Q(post__farmer=request.user) | Q(buyer=request.user), pk=order_id
    )
    with transaction.atomic():
        if order.status == "pending":
            order.status = "cancelled"
            order.save()
            CropPost.objects.filter(pk=order.post_id).update(
                quantity_kg=F("quantity_kg") + order.quantity
            )
            messages.success(request, "Order cancelled and stock restored.")
    return redirect("orders")


@farmer_required
@require_POST
def complete_order(request, order_id):
    order = get_object_or_404(Order, pk=order_id, post__farmer=request.user)
    if order.status == "pending":
        order.status = "completed"
        order.save()
        messages.success(request, "Order marked as completed.")
    return redirect("orders")


@login_required
def orders(request):
    if request.user.role == "farmer":
        qs = Order.objects.filter(post__farmer=request.user)
    else:
        qs = Order.objects.filter(buyer=request.user)
    qs = qs.select_related("post", "buyer", "post__farmer").order_by("-created_at")
    return render(request, "listings/orders.html", {"orders": qs})