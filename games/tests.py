from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Game, Rating, Review
from accounts.models import Block, Notification
from . import services
from .models import Game, Review, ReviewReply, ReviewReport

User = get_user_model()

FAKE_PAGE = {
    "next": None,
    "results": [
        {
            "id": 1,
            "name": "Fake Quest",
            "released": "2021-05-04",
            "background_image": "https://example.com/fake.jpg",
            "genres": [{"name": "Action"}, {"name": "RPG"}],
            "parent_platforms": [{"platform": {"name": "PC"}}],
        },
        {"id": 2, "name": "No Date Game", "released": None, "background_image": None, "genres": [], "parent_platforms": []},
    ],
}


class ImportGamesTests(TestCase):
    @override_settings(RAWG_API_KEY="")
    def test_needs_key(self):
        with self.assertRaises(CommandError):
            call_command("import_games")

    @override_settings(RAWG_API_KEY="abc")
    @patch("games.management.commands.import_games.requests.get")
    def test_import_saves_games_and_is_repeatable(self, mock_get):
        mock_get.return_value.json.return_value = FAKE_PAGE
        mock_get.return_value.raise_for_status.return_value = None
        call_command("import_games", count=2)
        call_command("import_games", count=2)
        self.assertEqual(Game.objects.count(), 2)
        game = Game.objects.get(title="Fake Quest")
        self.assertEqual(game.release_year, 2021)
        self.assertEqual(game.cover_url, "https://example.com/fake.jpg")
        self.assertEqual(sorted(g.name for g in game.genres.all()), ["Action", "RPG"])
        self.assertEqual(mock_get.call_args.kwargs["params"]["key"], "abc")


class AccountsAndReviewsPersistTests(TestCase):
    def test_signup_login_rate_and_review(self):
        self.client.post(reverse("signup"), {"username": "celine", "password1": "pass-Word-123", "password2": "pass-Word-123"})
        user = get_user_model().objects.get(username="celine")
        self.client.force_login(user)
        game = Game.objects.create(title="Test Game")
        self.client.post(reverse("game_detail", args=[game.pk]), {"score": "4", "body": "Great"})
        self.assertEqual(Rating.objects.get(user=user, game=game).score, 4)
        self.assertEqual(Review.objects.get(user=user, game=game).body, "Great")
        self.assertContains(self.client.get(reverse("home")), "Great")

class GameListSortTests(TestCase):
    def setUp(self):
        users = [get_user_model().objects.create_user(f"u{i}", password="x") for i in range(3)]
        self.alpha = Game.objects.create(title="Alpha", release_year=2010)
        self.beta = Game.objects.create(title="Beta", release_year=2020)
        self.gamma = Game.objects.create(title="Gamma")
        Rating.objects.create(user=users[0], game=self.alpha, score=2)
        Rating.objects.create(user=users[0], game=self.beta, score=5)
        Rating.objects.create(user=users[1], game=self.beta, score=4)

    def titles(self, sort):
        response = self.client.get(reverse("game_list"), {"sort": sort})
        return [g.title for g in response.context["games"]]

    def test_sorts(self):
        self.assertEqual(self.titles("title"), ["Alpha", "Beta", "Gamma"])
        self.assertEqual(self.titles("-title"), ["Gamma", "Beta", "Alpha"])
        self.assertEqual(self.titles("rating"), ["Beta", "Alpha", "Gamma"])
        self.assertEqual(self.titles("-rating"), ["Alpha", "Beta", "Gamma"])
        self.assertEqual(self.titles("most_rated"), ["Beta", "Alpha", "Gamma"])
        self.assertEqual(self.titles("newest"), ["Beta", "Alpha", "Gamma"])
        self.assertEqual(self.titles("oldest"), ["Alpha", "Beta", "Gamma"])

    def test_bad_sort_falls_back_to_title(self):
        self.assertEqual(self.titles("nonsense"), ["Alpha", "Beta", "Gamma"])

    def test_sort_combines_with_search(self):
        response = self.client.get(reverse("game_list"), {"sort": "-title", "q": "a"})
        self.assertEqual([g.title for g in response.context["games"]], ["Gamma", "Beta", "Alpha"])


class FillMissingDetailsTests(TestCase):
    @override_settings(RAWG_API_KEY="abc")
    @patch("games.management.commands.import_games.requests.get")
    def test_seed_game_gets_cover_description_and_developer(self, mock_get):
        game = Game.objects.create(title="Celeste", description="")

        def fake_get(url, params, timeout):
            response = mock_get.return_value.__class__()
            response.raise_for_status = lambda: None
            if url.endswith("/games") and "search" in params:
                response.json = lambda: {"results": [{"id": 99, "name": "Celeste"}]}
            elif url.endswith("/games/99"):
                response.json = lambda: {
                    "background_image": "https://example.com/celeste.jpg",
                    "description_raw": "Climb the mountain.",
                    "developers": [{"name": "Maddy Makes Games"}],
                }
            else:
                response.json = lambda: {"results": [], "next": None}
            return response

        mock_get.side_effect = fake_get
        call_command("import_games", count=1)
        game.refresh_from_db()
        self.assertEqual(game.cover_url, "https://example.com/celeste.jpg")
        self.assertEqual(game.description, "Climb the mountain.")
        self.assertEqual(game.developer, "Maddy Makes Games")
        self.assertEqual(game.rawg_id, 99)

    def test_reseeding_keeps_cover_added_later(self):
        call_command("seed_games")
        game = Game.objects.get(title="Hades")
        game.cover_url = "https://example.com/hades.jpg"
        game.save()
        call_command("seed_games")
        game.refresh_from_db()
        self.assertEqual(game.cover_url, "https://example.com/hades.jpg")


class ReviewReactionAndReplyTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.author = User.objects.create_user("author", password="pass-Word-123")
        self.reader = User.objects.create_user("reader", password="pass-Word-123")
        self.game = Game.objects.create(title="Test Game")
        rating = Rating.objects.create(user=self.author, game=self.game, score=4)
        self.review = Review.objects.create(user=self.author, game=self.game, rating=rating, body="Nice")
        self.client.force_login(self.reader)

    def react(self, value):
        return self.client.post(reverse("react_to_review", args=[self.review.pk]), {"value": value})

    def test_like_dislike_and_toggle_off(self):
        self.react(1)
        self.assertEqual(self.review.reactions.get(user=self.reader).value, 1)
        self.react(-1)
        self.assertEqual(self.review.reactions.get(user=self.reader).value, -1)
        self.react(-1)
        self.assertFalse(self.review.reactions.exists())

    def test_counts_show_on_game_page(self):
        self.react(1)
        page = self.client.get(reverse("game_detail", args=[self.game.pk]))
        review = page.context["reviews"][0]
        self.assertEqual((review.likes, review.dislikes, review.my_reaction), (1, 0, 1))

    def test_reply(self):
        response = self.client.post(
            reverse("reply_to_review", args=[self.review.pk]),
            {"body": "Agreed!", "next": reverse("game_detail", args=[self.game.pk])},
        )
        self.assertRedirects(response, reverse("game_detail", args=[self.game.pk]))
        self.assertEqual(self.review.replies.get().body, "Agreed!")
        self.assertContains(self.client.get(reverse("game_detail", args=[self.game.pk])), "Agreed!")

    def test_empty_reply_is_ignored(self):
        self.client.post(reverse("reply_to_review", args=[self.review.pk]), {"body": "   "})
        self.assertFalse(self.review.replies.exists())

    def test_outside_redirect_is_ignored(self):
        response = self.client.post(
            reverse("react_to_review", args=[self.review.pk]), {"value": 1, "next": "https://evil.example/"}
        )
        self.assertTrue(response["Location"].startswith(f"/games/{self.game.pk}/"))

    def test_logged_out_cannot_react(self):
        self.client.logout()
        response = self.react(1)
        self.assertEqual(response.status_code, 302)
        self.assertIn("/accounts/login/", response["Location"])
        self.assertFalse(self.review.reactions.exists())


class SearchAndFeedTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.me = User.objects.create_user("celine", password="pass-Word-123")
        self.friend = User.objects.create_user("katia", password="pass-Word-123")
        self.stranger = User.objects.create_user("stranger", password="pass-Word-123")
        self.game = Game.objects.create(title="Hades")
        for user, text in [(self.friend, "Friend review"), (self.stranger, "Stranger review")]:
            rating = Rating.objects.create(user=user, game=self.game, score=5)
            Review.objects.create(user=user, game=self.game, rating=rating, body=text)

    def test_search_finds_games_and_users(self):
        response = self.client.get(reverse("search"), {"q": "kat"})
        self.assertEqual([u.username for u in response.context["users"]], ["katia"])
        response = self.client.get(reverse("search"), {"q": "had"})
        self.assertEqual([g.title for g in response.context["games"]], ["Hades"])

    def test_feed_only_shows_people_you_follow(self):
        from accounts.models import Follow

        Follow.objects.create(follower=self.me, following=self.friend)
        self.client.force_login(self.me)
        response = self.client.get(reverse("feed"))
        self.assertContains(response, "Friend review")
        self.assertNotContains(response, "Stranger review")

    def test_feed_needs_login(self):
        self.assertEqual(self.client.get(reverse("feed")).status_code, 302)

    def test_login_goes_to_feed(self):
        response = self.client.post(reverse("login"), {"username": "celine", "password": "pass-Word-123"})
        self.assertRedirects(response, reverse("feed"))

class ReviewModerationAndBlockFilterTests(TestCase):
    def setUp(self):
        self.alice = User.objects.create_user(username="alice", password="password123")
        self.bob = User.objects.create_user(username="bob", password="password123")
        self.game = Game.objects.create(title="Elden Ring")
        self.review = Review.objects.create(user=self.bob, game=self.game, body="Great game!")

    def test_report_review(self):
        self.client.login(username="alice", password="password123")
        self.client.post(
            reverse("report_review", args=[self.review.pk]),
            {"reason": "rude", "details": "Offensive remark"},
        )
        self.assertTrue(ReviewReport.objects.filter(review=self.review, reporter=self.alice).exists())

    def test_reply_creates_notification(self):
        self.client.login(username="alice", password="password123")
        self.client.post(
            reverse("reply_to_review", args=[self.review.pk]),
            {"body": "Totally agree!"},
        )
        self.assertTrue(
            Notification.objects.filter(recipient=self.bob, actor=self.alice).exists()
        )

    def test_blocked_user_reviews_and_replies_are_hidden(self):
        alice_review = Review.objects.create(user=self.alice, game=self.game, body="Loved it")
        ReviewReply.objects.create(user=self.bob, review=alice_review, body="Bob reply")

        Block.objects.create(blocker=self.alice, blocked=self.bob)

        visible_reviews = list(services.with_review_stats(Review.objects.all(), self.alice))
        self.assertEqual(visible_reviews, [alice_review])
        self.assertEqual(visible_reviews[0].reply_count, 0)
        self.assertEqual(list(visible_reviews[0].replies.all()), [])

    def test_author_can_delete_own_review(self):
        self.client.login(username="bob", password="password123")
        self.client.post(reverse("delete_review", args=[self.review.pk]))
        self.assertFalse(Review.objects.filter(pk=self.review.pk).exists())