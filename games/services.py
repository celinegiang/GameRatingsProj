from itertools import chain

from django.db.models import Avg, Count, OuterRef, Prefetch, Q, Subquery

from .models import Rating, Review, ReviewReaction, ReviewReply


def with_rating_stats(games):
    """Add .avg_rating and .num_ratings to every game in a Game queryset."""
    return games.annotate(
        avg_rating=Avg("ratings__score"),
        num_ratings=Count("ratings", distinct=True),
    )


def set_rating(user, game, score, review_text=""):
    """Create or update this user's rating for a game (and optional review).

    Raises ValueError if score is not a whole number from 1 to 5."""
    if isinstance(score, bool) or not isinstance(score, int) or not 1 <= score <= 5:
        raise ValueError("score must be a whole number from 1 to 5")

    rating, _ = Rating.objects.update_or_create(
        user=user, game=game, defaults={"score": score}
    )
    review_text = (review_text or "").strip()
    if review_text:
        Review.objects.update_or_create(
            user=user, game=game, defaults={"rating": rating, "body": review_text}
        )
    return rating


def get_user_rating(user, game):
    """The user's Rating for this game, or None (also None if logged out)."""
    if not user.is_authenticated:
        return None
    return Rating.objects.filter(user=user, game=game).first()


def recent_reviews(limit=10):
    """Newest reviews first, with user/game/rating preloaded for templates."""
    return Review.objects.select_related("user", "game", "rating")[:limit]

def with_review_stats(reviews, user=None):
    """Add .likes, .dislikes, .reply_count and .my_reaction (1, -1 or None) to a Review queryset,
    and preload each review's replies with their authors. Reviews and replies from users
    the viewer has blocked (or who blocked the viewer) are left out."""
    from accounts.models import Block
    hidden_ids = Block.hidden_user_ids(user)
    replies_qs = ReviewReply.objects.select_related("user__profile")
    if hidden_ids:
        reviews = reviews.exclude(user_id__in=hidden_ids)
        replies_qs = replies_qs.exclude(user_id__in=hidden_ids)

    reviews = reviews.select_related("user__profile", "game", "rating").annotate(
        likes=Count("reactions", filter=Q(reactions__value=ReviewReaction.LIKE), distinct=True),
        dislikes=Count("reactions", filter=Q(reactions__value=ReviewReaction.DISLIKE), distinct=True),
        reply_count=Count("replies", filter=~Q(replies__user_id__in=hidden_ids), distinct=True),
    ).prefetch_related(Prefetch("replies", queryset=replies_qs))
    if user is not None and user.is_authenticated:
        mine = ReviewReaction.objects.filter(review=OuterRef("pk"), user=user).values("value")[:1]
        reviews = reviews.annotate(my_reaction=Subquery(mine))
    return reviews


def react(user, review, value):
    """Like (1) or dislike (-1) a review. Choosing the same reaction again removes it."""
    if value not in (ReviewReaction.LIKE, ReviewReaction.DISLIKE):
        raise ValueError("value must be 1 (like) or -1 (dislike)")
    existing = ReviewReaction.objects.filter(user=user, review=review).first()
    if existing and existing.value == value:
        existing.delete()
        return None
    reaction, _ = ReviewReaction.objects.update_or_create(
        user=user, review=review, defaults={"value": value}
    )
    return reaction


def add_reply(user, review, body):
    body = (body or "").strip()
    if not body:
        raise ValueError("reply can't be empty")
    return ReviewReply.objects.create(user=user, review=review, body=body[:1000])


def activity_feed(user, limit=30):
    """Recent ratings, reviews and replies from the people this user follows, newest first.

    Each item is a dict with kind ("rating", "review" or "reply"), user, game, time and object."""
    followed = user.following_links.values("following")

    reviews = with_review_stats(
        Review.objects.filter(user__in=followed), user
    ).order_by("-created_at")[:limit]
    reviewed = {(r.user_id, r.game_id) for r in reviews}

    ratings = (
        Rating.objects.filter(user__in=followed)
        .select_related("user__profile", "game")
        .order_by("-created_at")[:limit]
    )
    replies = (
        ReviewReply.objects.filter(user__in=followed)
        .select_related("user__profile", "review__user", "review__game")
        .order_by("-created_at")[:limit]
    )

    items = chain(
        ({"kind": "review", "user": r.user, "game": r.game, "time": r.created_at, "object": r} for r in reviews),
        # a rating that already has a review shows up as that review instead
        ({"kind": "rating", "user": r.user, "game": r.game, "time": r.created_at, "object": r}
         for r in ratings if (r.user_id, r.game_id) not in reviewed),
        ({"kind": "reply", "user": r.user, "game": r.review.game, "time": r.created_at, "object": r} for r in replies),
    )
    return sorted(items, key=lambda item: item["time"], reverse=True)[:limit]
