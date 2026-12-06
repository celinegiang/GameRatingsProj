import requests
from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from games.models import Game, Genre, Platform

RAWG_URL = "https://api.rawg.io/api/games"


def fetch(url, **params):
    params["key"] = settings.RAWG_API_KEY
    response = requests.get(url, params=params, timeout=20)
    response.raise_for_status()
    return response.json()


class Command(BaseCommand):
    help = "Import popular games from the RAWG API into the database."

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=40, help="how many games to import")
        parser.add_argument("--details", action="store_true", help="also fetch description and developer (1 extra request per game)")

    def handle(self, *args, **options):
        if not settings.RAWG_API_KEY:
            raise CommandError("RAWG_API_KEY is not set. Add it to your .env file.")

        wanted = options["count"]
        saved = 0
        page = 1
        while saved < wanted:
            try:
                data = fetch(RAWG_URL, page=page, page_size=min(40, wanted - saved), ordering="-added")
            except requests.RequestException as error:
                raise CommandError(f"RAWG request failed: {error}")
            results = data.get("results", [])
            if not results:
                break
            for item in results:
                self.save_game(item, options["details"])
                saved += 1
            if not data.get("next"):
                break
            page += 1

        self.stdout.write(self.style.SUCCESS(f"Imported {saved} games. Total in database: {Game.objects.count()}."))

    def save_game(self, item, details):
        year = (item.get("released") or "")[:4]
        defaults = {
            "release_year": int(year) if year.isdigit() else None,
            "cover_url": item.get("background_image") or "",
        }
        if details:
            extra = fetch(f"{RAWG_URL}/{item['id']}")
            defaults["description"] = extra.get("description_raw", "")
            defaults["developer"] = ", ".join(d["name"] for d in extra.get("developers", []))[:200]

        game, _ = Game.objects.update_or_create(title=item["name"][:200], defaults=defaults)
        game.genres.set([Genre.objects.get_or_create(name=g["name"])[0] for g in item.get("genres", [])])
        game.platforms.set(
            [Platform.objects.get_or_create(name=p["platform"]["name"])[0] for p in item.get("parent_platforms", [])]
        )