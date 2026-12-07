# Create your views here.

from django.conf import settings
from django.contrib.auth.models import User
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.views.decorators.http import require_POST
from django.views.static import serve
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .models import Block, ChatMessage, ChatRoom, Follow, MessageReport, Notification, Profile, StoredFile
from games import services as game_services
from games.models import Rating, Review
from django.contrib.auth.decorators import login_required
from .forms import UserUpdateForm, ProfileUpdateForm


def register(request):
    if request.method == 'POST':
        #if user submitted the form data
        form = UserCreationForm(request.POST)

        if form.is_valid():
            user = form.save() #save the new user to database

            Profile.objects.create(user=user)#create profile for user

            username = form.cleaned_data.get('username')
            messages.success(request, f'Account created for {username}! You can now log in.')
            return redirect('login') #send straight login page
    else:
        #if arriving look at page
        form = UserCreationForm()
    
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def profile(request):
    profile, created = Profile.objects.get_or_create(
        user=request.user
    )


    if request.method == 'POST':

        u_form = UserUpdateForm(
            request.POST,
            instance=request.user
        )

        p_form = ProfileUpdateForm(
            request.POST,
            request.FILES,
            instance=profile
        )

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()

            messages.success(
                request,
                'Profile updated!'
            )

            return redirect('profile')

    else:

        u_form = UserUpdateForm(
            instance=request.user
        )

        p_form = ProfileUpdateForm(
            instance=request.user.profile
        )

    context = {
        'u_form': u_form,
        'p_form': p_form
    }

    return render(
        request,
        'users/profile.html',
        context
    )



def media_file(request, path):
    """Serve an uploaded file from the database, or from the media folder for older files."""
    normalized_path = path.replace("\\", "/")
    stored = StoredFile.objects.filter(name__in=[path, normalized_path, path.replace("/", "\\")]).first()   
    if stored:
        response = HttpResponse(bytes(stored.content), content_type=stored.content_type)
        response["Cache-Control"] = "public, max-age=86400"
        return response
    return serve(request, path, document_root=settings.MEDIA_ROOT)


def user_profile(request, username):
    """Public profile page: picture, bio, follow button, friends and reviews."""
    person = get_object_or_404(User, username=username)
    Profile.objects.get_or_create(user=person)

    followers = User.objects.filter(following_links__following=person)
    following = User.objects.filter(follower_links__follower=person)
    friends = following.filter(following_links__following=person)

    is_following = request.user.is_authenticated and Follow.objects.filter(
        follower=request.user, following=person
    ).exists()
    follows_you = request.user.is_authenticated and Follow.objects.filter(
        follower=person, following=request.user
    ).exists()
    is_blocked = request.user.is_authenticated and Block.objects.filter(
        blocker=request.user, blocked=person
    ).exists()

    reviews = game_services.with_review_stats(
        Review.objects.filter(user=person).select_related("game"), request.user
    )
    context = {
        "person": person,
        "followers": followers,
        "following": following,
        "friends": friends,
        "is_following": is_following,
        "follows_you": follows_you,
        "reviews": reviews,
        "num_ratings": Rating.objects.filter(user=person).count(),
        "is_blocked": is_blocked
    }
    return render(request, "users/user_profile.html", context)


@login_required
@require_POST
def toggle_follow(request, username):
    person = get_object_or_404(User, username=username)
    if person == request.user:
        messages.error(request, "You can't follow yourself.")
    elif Block.objects.filter(blocker=request.user, blocked=person).exists() or Block.objects.filter(blocker=person, blocked=request.user).exists():
        messages.error(request, "You cannot follow this user.")
    else:
        link = Follow.objects.filter(follower=request.user, following=person)
        if link.exists():
            link.delete()
            messages.success(request, f"You unfollowed {person.username}.")
        else:
            Follow.objects.create(follower=request.user, following=person)
            Notification.objects.create(
                recipient=person,
                actor=request.user,
                text=f"@{request.user.username} started following you.",
                link=f"/users/{request.user.username}/",)
            if Follow.objects.filter(follower=person, following=request.user).exists():
                messages.success(request, f"You and {person.username} are now friends!")
            else:
                messages.success(request, f"You are now following {person.username}.")
    return redirect("user_profile", username=person.username)

@login_required
def inbox(request):
    rooms = request.user.chat_rooms.order_by("-updated_at")
    return render(request, "users/inbox.html", {"rooms": rooms})

@login_required
def start_dm(request, username):
    other = get_object_or_404(User, username=username)
    if other == request.user:
        return redirect("inbox")
    if Block.objects.filter(blocker=request.user, blocked=other).exists() or Block.objects.filter(blocker=other, blocked=request.user).exists():
        messages.error(request, "You cannot message this user.")
        return redirect("user_profile", username=other.username)
    room = ChatRoom.objects.filter(is_group=False, participants=request.user).filter(participants=other).first()
    if not room:
        room = ChatRoom.objects.create(is_group=False)
        room.participants.add(request.user, other)
    return redirect("chat_room", room_id=room.id)

@login_required
def create_group(request):
    other_users = User.objects.exclude(id=request.user.id).exclude(
        id__in=Block.hidden_user_ids(request.user)
    ).order_by("username")
    if request.method == "POST":
        name = request.POST.get("name", "").strip()[:100]
        members = list(other_users.filter(id__in=request.POST.getlist("members")))
        if name and members:
            room = ChatRoom.objects.create(name=name, is_group=True)
            room.participants.add(request.user, *members)
            return redirect("chat_room", room_id=room.id)
        messages.error(request, "Give the group a name and pick at least one member.")
    return render(request, "users/create_group.html", {"other_users": other_users})

@login_required
def chat_room(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id, participants=request.user)
    others = room.participants.exclude(id=request.user.id)
    blocked = not room.is_group and others.filter(id__in=Block.hidden_user_ids(request.user)).exists()
    if request.method == "POST":
        body = request.POST.get("body", "").strip()[:2000]
        if blocked:
            messages.error(request, "You cannot message this user.")
        elif body:
            ChatMessage.objects.create(room=room, sender=request.user, body=body)
            room.save()
            for member in room.participants.exclude(id=request.user.id):
                Notification.objects.create(
                    recipient=member,
                    actor=request.user,
                    text=f"@{request.user.username} sent a message: {body[:40]}",
                    link=f"/messages/room/{room.id}/",)
        return redirect("chat_room", room_id=room.id)
    return render(request, "users/chat_room.html", {"room": room, "blocked": blocked})

@login_required
@require_POST
def report_message(request, message_id):
    msg = get_object_or_404(ChatMessage, id=message_id, room__participants=request.user)
    if msg.sender == request.user:
        messages.error(request, "You cannot report your own message.")
        return redirect("chat_room", room_id=msg.room.id)

    reason = request.POST.get("reason", "rude")
    if reason not in dict(MessageReport.REASON_CHOICES):
        reason = "other"
    _, created = MessageReport.objects.get_or_create(
        message=msg,
        reporter=request.user,
        defaults={"reason": reason},
    )
    if created:
        messages.success(request, "Message reported for moderation.")
    else:
        messages.info(request, "You already reported this message.")

    return redirect("chat_room", room_id=msg.room.id)

@login_required
def notifications_list(request):
    notes = request.user.notifications.all()[:30]
    unread_count = request.user.notifications.filter(is_read=False).count()
    return render(
        request,
        "users/notifications.html",
        {"notifications": notes, "unread_count": unread_count},
    )

@login_required
def read_notification(request, notif_id):
    notif = get_object_or_404(Notification, id=notif_id, recipient=request.user)
    if not notif.is_read:
        notif.is_read = True
        notif.save(update_fields=["is_read"])
    if request.GET.get("stay"):
        return redirect("notifications")
    return redirect(notif.link or "notifications")


@login_required
@require_POST
def mark_all_notifications_read(request):
    request.user.notifications.filter(is_read=False).update(is_read=True)
    return redirect("notifications")

@login_required
@require_POST
def toggle_block(request, username):
    person = get_object_or_404(User, username=username)
    if person == request.user:
        messages.error(request, "You cannot block yourself.")
        return redirect("user_profile", username=person.username)

    link = Block.objects.filter(blocker=request.user, blocked=person)
    if link.exists():
        link.delete()
        messages.success(request, f"You unblocked @{person.username}.")
    else:
        Block.objects.create(blocker=request.user, blocked=person)
        Follow.objects.filter(follower=request.user, following=person).delete()
        Follow.objects.filter(follower=person, following=request.user).delete()
        messages.success(request, f"You blocked @{person.username}.")
    return redirect("user_profile", username=person.username)

@login_required
@require_POST
def leave_group(request, room_id):
    room = get_object_or_404(ChatRoom, id=room_id, is_group=True, participants=request.user)
    room.participants.remove(request.user)
    if room.participants.count() == 0:
        room.delete()
    messages.success(request, f"You left {room.name}.")
    return redirect("inbox")

@login_required
@require_POST
def delete_message(request, msg_id):
    msg = get_object_or_404(ChatMessage, id=msg_id, room__participants=request.user)
    if msg.sender != request.user and not request.user.is_staff:
        messages.error(request, "You do not have permission to delete this message.")
        return redirect("chat_room", room_id=msg.room.id)

    room_id = msg.room.id
    msg.delete()
    messages.success(request, "Message deleted.")
    return redirect("chat_room", room_id=room_id)