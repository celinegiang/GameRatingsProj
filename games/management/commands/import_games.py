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
    help = (
        "Import popular games from the RAWG API, then fill in missing cover images, "
        "descriptions and developers. Safe to run repeatedly."
    )

    def add_arguments(self, parser):
        parser.add_argument("--count", type=int, default=40, help="how many popular games to import")
        parser.add_argument(
            "--no-fill",
            action="store_true",
            help="skip filling in missing covers and descriptions (saves API requests)",
        )

    def handle(self, *args, **options):
        if not settings.RAWG_API_KEY:
            raise CommandError("RAWG_API_KEY is not set. Add it to your .env file.")

        try:
            saved = self.import_popular(options["count"])
            filled = 0 if options["no_fill"] else self.fill_missing()
        except requests.RequestException as error:
            raise CommandError(f"RAWG request failed: {error}")

        self.stdout.write(
            self.style.SUCCESS(
                f"Imported {saved} games and filled in details for {filled}. "
                f"Total in database: {Game.objects.count()}."
            )
        )

    def import_popular(self, wanted):
        saved = 0
        page = 1
        while saved < wanted:
            data = fetch(RAWG_URL, page=page, page_size=min(40, wanted - saved), ordering="-added")
            results = data.get("results", [])
            if not results:
                break
            for item in results:
                self.save_game(item)
                saved += 1
            if not data.get("next"):
                break
            page += 1
        return saved

    def save_game(self, item):
        year = (item.get("released") or "")[:4]
        defaults = {"release_year": int(year) if year.isdigit() else None}
        if item.get("background_image"):
            defaults["cover_url"] = item["background_image"]
        if not Game.objects.filter(rawg_id=item["id"]).exclude(title=item["name"][:200]).exists():
            defaults["rawg_id"] = item["id"]

        game, _ = Game.objects.update_or_create(title=item["name"][:200], defaults=defaults)
        game.genres.set([Genre.objects.get_or_create(name=g["name"])[0] for g in item.get("genres", [])])
        game.platforms.set(
            [Platform.objects.get_or_create(name=p["platform"]["name"])[0] for p in item.get("parent_platforms", [])]
        )
        return game

    def fill_missing(self):
        """Give every game a cover, description and developer, using RAWG's game details."""
        filled = 0
        missing = Game.objects.filter(cover_url="") | Game.objects.filter(description="") | Game.objects.filter(developer="")
        for game in missing.distinct():
            rawg_id = game.rawg_id or self.find_rawg_id(game.title)
            if not rawg_id:
                continue
            details = fetch(f"{RAWG_URL}/{rawg_id}")
            changed = []
            if not game.cover_url and details.get("background_image"):
                game.cover_url = details["background_image"]
                changed.append("cover_url")
            if not game.description and details.get("description_raw"):
                game.description = details["description_raw"].strip()
                changed.append("description")
            if not game.developer and details.get("developers"):
                game.developer = ", ".join(d["name"] for d in details["developers"])[:200]
                changed.append("developer")
            if not game.rawg_id and not Game.objects.filter(rawg_id=rawg_id).exists():
                game.rawg_id = rawg_id
                changed.append("rawg_id")
            if changed:
                game.save(update_fields=changed)
                filled += 1
        return filled

    def find_rawg_id(self, title):
        """Look a game up on RAWG by its title (used for games from games.json)."""
        results = fetch(RAWG_URL, search=title, search_precise="true", page_size=5).get("results", [])
        for item in results:
            if item.get("name", "").casefold() == title.casefold():
                return item["id"]
        for item in results:
            if item.get("name", "").casefold().startswith(title.casefold()):
                return item["id"]
        return None
