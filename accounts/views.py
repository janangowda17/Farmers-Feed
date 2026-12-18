from django.contrib import messages
from django.contrib.auth import login, get_user_model
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from chat.models import Message
from .forms import SignUpForm, ProfileForm


def signup(request):
    if request.method == 'POST':
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('home')
    else:
        form = SignUpForm()
    return render(request, 'accounts/signup.html', {'form': form})


@login_required
def edit_profile(request):
    form = ProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Profile updated.')
        return redirect('farmer_profile', username=request.user.username)
    return render(request, 'accounts/edit_profile.html', {'form': form})


def farmer_profile(request, username):
    profile_user = get_object_or_404(get_user_model(), username=username)

    can_see_phone = False
    if request.user.is_authenticated:
        if request.user == profile_user:
            can_see_phone = True
        else:
            # Only after at least one message has been exchanged with this farmer
            can_see_phone = Message.objects.filter(
                conversation__farmer=profile_user,
                conversation__buyer=request.user,
            ).exists()

    return render(request, 'accounts/farmer_profile.html', {
        'profile_user': profile_user,
        'can_see_phone': can_see_phone,
    })