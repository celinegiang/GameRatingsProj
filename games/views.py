from django.contrib.auth.views import redirect_to_login
from django.db.models import F
from django.shortcuts import get_object_or_404, redirect, render

from . import services
from .forms import RatingForm
from .models import Game, Genre, Platform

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
            "recent_reviews": services.recent_reviews(6),
        },
    )


def about(request):
    """About page with the team."""
    return render(request, "about.html")

def game_list(request):
    q = request.GET.get("q", "").strip()
    genre = request.GET.get("genre", "").strip()
    platform = request.GET.get("platform", "").strip()
    year = request.GET.get("year", "").strip()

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

    games = services.with_rating_stats(games)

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
            "reviews": game.reviews.select_related("user", "rating"),
        },
    )