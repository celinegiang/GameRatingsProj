from django.contrib import messages
from django.contrib.auth import get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import redirect_to_login
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST
from django.db.models import Count, F
from django.shortcuts import get_object_or_404, redirect, render
from .models import ReviewReport
from accounts.models import Notification

from . import services
from .forms import RatingForm
from .models import Game, Genre, Platform, Review, ReviewReply

def home(request):
    """Homepage: popular games and the most recent reviews."""
    popular_games = services.with_rating_stats(
        Game.objects.prefetch_related("genres")
    ).order_by(F("num_ratings").desc(), F("avg_rating").desc(nulls_last=True), "title")[:6]
    return render(
        request,
        "home.html",
        {
            "popular_games": popular_games,
            "recent_reviews": services.with_review_stats(Review.objects.all(), request.user)[:6],
        },
    )


def about(request):
    """About page with the team and a strip of covers from the catalog."""
    cover_games = Game.objects.exclude(cover_url="").order_by("title")[:8]
    return render(request, "about.html", {"cover_games": cover_games})

# Sort choices for the game list: URL value -> (label, ordering)
SORT_OPTIONS = {
    "title": ("Title (A-Z)", ["title"]),
    "-title": ("Title (Z-A)", ["-title"]),
    "rating": ("Highest rated", [F("avg_rating").desc(nulls_last=True), "-num_ratings", "title"]),
    "-rating": ("Lowest rated", [F("avg_rating").asc(nulls_last=True), "title"]),
    "most_rated": ("Most ratings", ["-num_ratings", F("avg_rating").desc(nulls_last=True), "title"]),
    "newest": ("Newest release", [F("release_year").desc(nulls_last=True), "title"]),
    "oldest": ("Oldest release", [F("release_year").asc(nulls_last=True), "title"]),
}


def game_list(request):
    q = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "").strip()
    platform = request.GET.get("platform", "").strip()
    year = request.GET.get("year", "").strip()
    sort = request.GET.get("sort", "title")
    if sort not in SORT_OPTIONS:
        sort = "title"  # ignore junk like ?sort=abc

    games = Game.objects.prefetch_related("genres", "platforms")
    if q:
        games = games.filter(title__icontains=q)
    if genre:
        games = games.filter(genres__name=genre)
    if platform:
        games = games.filter(platforms__name=platform)
    if year.isdigit():
        games = games.filter(release_year=int(year))
    else:
        year = ""  # ignore junk like ?year=abc

    games = services.with_rating_stats(games).order_by(*SORT_OPTIONS[sort][1])

    years = (
        Game.objects.exclude(release_year=None)
        .order_by("-release_year")
        .values_list("release_year", flat=True)
        .distinct()
    )

    context = {
        "games": games,
        "genres": Genre.objects.all(),
        "platforms": Platform.objects.all(),
        "years": years,
        "q": q,
        "genre": genre,
        "platform": platform,
        "year": year,
        "sort": sort,
        "sort_options": [(value, label) for value, (label, _) in SORT_OPTIONS.items()],
    }
    return render(request, "games/game_list.html", context)

def game_detail(request, pk):
    game = get_object_or_404(
        Game.objects.prefetch_related("genres", "platforms"), pk=pk
    )
    user_rating = services.get_user_rating(request.user, game)

    if request.method == "POST":
        if not request.user.is_authenticated:
            return redirect_to_login(request.get_full_path())
        form = RatingForm(request.POST)
        if form.is_valid():
            services.set_rating(
                request.user,
                game,
                form.cleaned_data["score"],
                form.cleaned_data["body"],
            )
            return redirect("game_detail", pk=game.pk)
    else:
        initial = {}
        if user_rating:
            initial["score"] = user_rating.score
            if hasattr(user_rating, "review"):
                initial["body"] = user_rating.review.body
        form = RatingForm(initial=initial)

    return render(
        request,
        "games/game_detail.html",
        {
            "game": game,
            "form": form,
            "user_rating": user_rating,
            "avg_rating": game.average_rating(),
            "num_ratings": game.ratings.count(),
            "reviews": services.with_review_stats(game.reviews.all(), request.user),
        },
    )


def _back(request, fallback):
    """Return to the page the form was on, if it is a page on this site."""
    target = request.POST.get("next", "") or request.META.get("HTTP_REFERER", "")
    if url_has_allowed_host_and_scheme(target, allowed_hosts={request.get_host()}):
        return redirect(target)
    return redirect(fallback)


@login_required
@require_POST
def react_to_review(request, pk):
    review = get_object_or_404(Review, pk=pk)
    try:
        services.react(request.user, review, int(request.POST.get("value", 0)))
    except ValueError:
        messages.error(request, "Something went wrong with that reaction.")
    return _back(request, f"{review.game.get_absolute_url()}#review-{review.pk}")


@login_required
@require_POST
def reply_to_review(request, pk):
    review = get_object_or_404(Review, pk=pk)
    try:
        services.add_reply(request.user, review, request.POST.get("body", ""))
        if review.user != request.user:
            Notification.objects.create(
                recipient=review.user,
                actor=request.user,
                text=f"@{request.user.username} replied to your review on {review.game.title}.",
                link=f"/games/{review.game.pk}/#review-{review.pk}",
            )
    except ValueError:
        messages.error(request, "Your reply was empty.")
    return _back(request, f"{review.game.get_absolute_url()}#review-{review.pk}")


def search(request):
    """Search games and users from the navigation bar."""
    q = request.GET.get("q", "").strip()
    games, users = [], []
    if q:
        games = services.with_rating_stats(
            Game.objects.filter(title__icontains=q).prefetch_related("genres")
        ).order_by("title")[:24]
        users = (
            get_user_model().objects.filter(username__icontains=q, is_active=True)
            .select_related("profile")
            .order_by("username")[:24]
        )
    return render(request, "games/search.html", {"q": q, "games": games, "users": users})


@login_required
def feed(request):
    """Home page for a logged-in user: recent activity from the people they follow."""
    User = get_user_model()
    following_ids = request.user.following_links.values("following")
    suggestions = (
        User.objects.exclude(pk=request.user.pk)
        .exclude(pk__in=following_ids)
        .filter(is_active=True)
        .annotate(num_reviews=Count("reviews"))
        .filter(num_reviews__gt=0)
        .select_related("profile")
        .order_by("-num_reviews", "username")[:6]
    )
    return render(
        request,
        "games/feed.html",
        {
            "activity": services.activity_feed(request.user),
            "following_count": request.user.following_links.count(),
            "suggestions": suggestions,
        },
    )

@login_required
@require_POST
def report_review(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if review.user == request.user:
        messages.error(request, "You cannot report your own review.")
        return _back(request, review.game.get_absolute_url())

    reason = request.POST.get("reason", "rude")
    if reason not in dict(ReviewReport.REASON_CHOICES):
        reason = "other"
    details = request.POST.get("details", "").strip()[:300]

    _, created = ReviewReport.objects.get_or_create(
        review=review,
        reporter=request.user,
        defaults={"reason": reason, "details": details},
    )
    if created:
        messages.success(request, "Thank you. This review has been reported for moderation.")
    else:
        messages.info(request, "You have already reported this review.")

    return _back(request, review.game.get_absolute_url())

@login_required
@require_POST
def delete_review(request, pk):
    review = get_object_or_404(Review, pk=pk)
    if review.user != request.user and not request.user.is_staff:
        messages.error(request, "You do not have permission to delete this review.")
        return _back(request, review.game.get_absolute_url())

    game_url = review.game.get_absolute_url()
    review.delete()
    messages.success(request, "Review deleted.")
    return _back(request, game_url)

@login_required
@require_POST
def delete_reply(request, pk):
    reply = get_object_or_404(ReviewReply, pk=pk)
    if reply.user != request.user and not request.user.is_staff:
        messages.error(request, "You do not have permission to delete this reply.")
        return _back(request, reply.review.game.get_absolute_url())

    game_url = f"{reply.review.game.get_absolute_url()}#review-{reply.review.pk}"
    reply.delete()
    messages.success(request, "Reply deleted.")
    return _back(request, game_url)

