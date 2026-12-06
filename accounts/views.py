# Create your views here.

from importlib.resources import path

from django.conf import settings
from django.contrib.auth.models import User
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.views.decorators.http import require_POST
from django.views.static import serve
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .models import Follow, Profile, StoredFile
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
    }
    return render(request, "users/user_profile.html", context)


@login_required
@require_POST
def toggle_follow(request, username):
    person = get_object_or_404(User, username=username)
    if person == request.user:
        messages.error(request, "You can't follow yourself.")
    else:
        link = Follow.objects.filter(follower=request.user, following=person)
        if link.exists():
            link.delete()
            messages.success(request, f"You unfollowed {person.username}.")
        else:
            Follow.objects.create(follower=request.user, following=person)
            if Follow.objects.filter(follower=person, following=request.user).exists():
                messages.success(request, f"You and {person.username} are now friends!")
            else:
                messages.success(request, f"You are now following {person.username}.")
    return redirect("user_profile", username=person.username)
