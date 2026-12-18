import os
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.http import Http404, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.http import require_POST

from listings.models import CropPost
from .context_processors import unread_count
from .models import Conversation, Message

ALLOWED_EXT = {'.jpg', '.jpeg', '.png', '.gif', '.webp',
               '.pdf', '.doc', '.docx', '.xls', '.xlsx', '.txt', '.csv'}
MAX_UPLOAD = 10 * 1024 * 1024  # 10 MB


def get_conversation_or_404(user, pk):
    convo = get_object_or_404(
        Conversation.objects.select_related('farmer', 'buyer', 'post'), pk=pk)
    if user.id not in (convo.farmer_id, convo.buyer_id):
        raise Http404
    return convo


def serialize(m, user):
    has_file = bool(m.attachment)
    return {
        'id': m.id,
        'text': m.text,
        'mine': m.sender_id == user.id,
        'time': timezone.localtime(m.created_at).strftime('%H:%M'),
        'file_url': m.attachment.url if has_file else '',
        'file_name': m.filename if has_file else '',
        'is_image': m.is_image if has_file else False,
    }


@login_required
def inbox(request):
    convos = (Conversation.objects
              .filter(Q(farmer=request.user) | Q(buyer=request.user))
              .select_related('farmer', 'buyer')
              .prefetch_related('messages'))
    items = []
    for c in convos:
        msgs = list(c.messages.all())
        items.append({
            'convo': c,
            'other': c.other_user(request.user),
            'last': msgs[-1] if msgs else None,
            'unread': sum(1 for m in msgs if not m.is_read and m.sender_id != request.user.id),
        })
    return render(request, 'chat/inbox.html', {'items': items})


@login_required
@require_POST
def start_chat(request, post_id):
    post = get_object_or_404(CropPost, pk=post_id)
    if request.user.role != 'buyer':
        messages.error(request, 'Only buyer accounts can start a chat with a farmer.')
        return redirect('post_detail', pk=post.pk)
    convo, created = Conversation.objects.get_or_create(
        farmer=post.farmer, buyer=request.user, defaults={'post': post})
    if not created and convo.post_id != post.pk:
        convo.post = post
        convo.save()
    return redirect('chat_room', pk=convo.pk)


@login_required
def chat_room(request, pk):
    convo = get_conversation_or_404(request.user, pk)
    convo.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)
    initial = [serialize(m, request.user) for m in convo.messages.all()]
    return render(request, 'chat/chat_room.html', {
        'convo': convo,
        'other': convo.other_user(request.user),
        'initial': initial,
    })


@login_required
@require_POST
def chat_send(request, pk):
    convo = get_conversation_or_404(request.user, pk)
    text = request.POST.get('text', '').strip()[:1000]
    f = request.FILES.get('attachment')

    if not text and not f:
        return JsonResponse({'ok': False, 'error': 'Type a message or attach a file.'}, status=400)
    if f:
        ext = os.path.splitext(f.name)[1].lower()
        if ext not in ALLOWED_EXT:
            return JsonResponse({'ok': False, 'error': 'This file type is not allowed.'}, status=400)
        if f.size > MAX_UPLOAD:
            return JsonResponse({'ok': False, 'error': 'File is too large (max 10 MB).'}, status=400)

    m = Message(conversation=convo, sender=request.user, text=text)
    if f:
        m.attachment = f
    m.save()
    convo.save(update_fields=['updated_at'])
    return JsonResponse({'ok': True, 'message': serialize(m, request.user)})


@login_required
def chat_poll(request, pk):
    convo = get_conversation_or_404(request.user, pk)
    try:
        after = int(request.GET.get('after', 0))
    except ValueError:
        after = 0
    new = convo.messages.filter(id__gt=after)
    data = [serialize(m, request.user) for m in new]
    convo.messages.filter(is_read=False).exclude(sender=request.user).update(is_read=True)
    return JsonResponse({'messages': data})


@login_required
def unread_api(request):
    return JsonResponse({'count': unread_count(request).get('unread_count', 0)})