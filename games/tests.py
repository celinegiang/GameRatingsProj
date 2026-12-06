from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse

from .models import Game, Rating, Review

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