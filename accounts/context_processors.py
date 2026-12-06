from .models import Block

def unread_notifications(request):
    if request.user.is_authenticated:
        return {
            "unread_count": request.user.notifications.filter(is_read=False).count(),
            "hidden_user_ids": Block.hidden_user_ids(request.user),
        }
    return {"unread_count": 0, "hidden_user_ids": []}

def unread_notifications(request):
    if request.user.is_authenticated:
        return {"unread_count": request.user.notifications.filter(is_read=False).count()}
    return {"unread_count": 0}

def unread_notifications(request):
    if request.user.is_authenticated:
        return {"unread_count": request.user.notifications.filter(is_read=False).count()}
    return {"unread_count": 0}