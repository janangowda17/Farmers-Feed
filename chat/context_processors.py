from django.db.models import Q
from .models import Message


def unread_count(request):
    if not request.user.is_authenticated:
        return {}
    count = (Message.objects
             .filter(is_read=False)
             .filter(Q(conversation__farmer=request.user) | Q(conversation__buyer=request.user))
             .exclude(sender=request.user)
             .count())
    return {'unread_count': count}