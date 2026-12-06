# GameRatingsProj (Gaming Diary)
Final Project for CSCI 3340 @ UTRGV
A video game version of Letterboxd

**Live website: https://gaming-diary-l1e4.onrender.com**
(It runs on Render's free plan, so the first visit after a quiet period can take about a minute to load.)

## About the project

Gaming Diary is a website where people browse a catalog of video games, rate them from 1 to 5, write reviews, and follow other players, like Letterboxd does for movies. It's built with Python and Django. Locally it uses SQLite, and the live site uses a Postgres database on Render, so accounts, ratings and reviews are saved online.

**What you can do on the site**
- Browse 120+ games with cover images and descriptions, and search, filter (genre, platform, year) and sort them (title, rating, number of ratings, release year)
- Sign up, log in, and rate and review games with clickable stars
- Like, dislike and reply to other people's reviews
- Visit any player's public profile, follow them, and become friends when you follow each other
- See a personal feed of what the people you follow have been rating, reviewing and replying to
- Search for games and players from the navigation bar
- Set a profile picture and bio, shown next to your reviews and replies

**Team and roles**

| Teammate | Responsibility |
|---|---|
| Celine Giang | Database and catalog: models, game data, search, filters and sorting, integration, deployment, social features |
| Katia Garcia | Front end: HTML, CSS, page design |
| Stephanie Rizo | Back end: accounts, profiles and ratings |

## Preliminary delivery checklist

| Requirement | Where it is |
|---|---|
| Project description | [About the project](#about-the-project) |
| Repository | https://github.com/celinegiang/GameRatingsProj |
| Live website | https://gaming-diary-l1e4.onrender.com |
| Environment created | Python virtual environment, `requirements.txt`, `.env.example`, and setup steps in [How to run it](#how-to-run-it) |
| Agile planning | [Agile planning](#agile-planning) |
| Deployment | [Deployment](#deployment) |

## What's new

**December 6, 2026**
- Public profile pages for every player, with followers, following and friends (people who follow each other)
- Follow and unfollow players. Logging in now opens your feed of their recent activity
- Search for games and players from the navigation bar
- Like, dislike and reply to reviews. Reviews and replies show the writer's profile picture
- Profile pictures are now saved in the database, so they no longer disappear when the site is redeployed
- The catalog grew from 47 to 123 games, and every game page has a cover image and an "About this game" description
- Sorting on the game list: title (A-Z or Z-A), highest or lowest rated, most ratings, newest or oldest release

**December 5, 2026**
- Deployed the site on Render with a Postgres database
- Game data now comes from the RAWG API instead of only a hand-written file
- Connected Katia's design to Django: every page shares one layout, navigation bar and stylesheet, and works on phones
- Secrets (secret key, RAWG key, database URL) moved out of the code into environment variables

## Agile planning

### Overview and stakeholders

Gaming Diary is a website like Letterboxd, but for video games: people browse a catalog, create an account, rate and review games, and follow each other.

| Stakeholder | What they care about |
|---|---|
| Visitors and gamers (end users) | Finding games and seeing what other people think of them |
| Reviewers (logged-in users) | Rating and reviewing games quickly, and talking about them with friends |
| Catalog maintainer (admin) | Keeping the game data accurate and easy to update |
| Development team (Celine, Katia, Stephanie) | A working project that is easy to build on together |
| Instructor, CSCI 3340 @ UTRGV | A complete project with documented agile planning |

### Context and goals

**Context:** this is the final project for CSCI 3340. A team of three builds it with Django, split into database, front end and back end.

**Goals**
1. Let anyone browse, search, filter and sort a catalog of games.
2. Let users sign up, log in, rate games from 1 to 5, and write short reviews.
3. Show ratings and recent reviews so people can see what others think.
4. Let users follow each other, react to and reply to reviews, and see their friends' activity.
5. Allow users to connect and communicate with each other.
6. Deliver one integrated, documented site that runs from a clean clone and is live online.

### Roles

| Person | Role |
|---|---|
| Celine Giang | Database and catalog developer (also integration, tests and deployment) |
| Katia Garcia | Front end developer |
| Stephanie Rizo | Back end developer (accounts, profiles and ratings) |

### Timeline and sprints

The work is split into sprints, done in order. Each sprint ends with a working version of the site merged into `main`.

| Sprint | Goal | Stories | Status |
|---|---|---|---|
| 1 | A searchable game catalog, accounts and the first page designs | A1-A6, B1, B2, D1 | Done |
| 2 | One integrated site where a user can sign up, log in, rate and review | B5, C1-C4, E1, E2 | Done |
| 3 | Connect the front end so the designed pages run inside Django | B3, D2 | Done |
| 4 | Make the site look and feel like one product | A7, C5, D3, D4 | Done |
| 5 | More content and social features | A8, A9, B4, B6, F1-F7 | Done |
| 6 | Deploy and demo | E3, E4 | Deploy done, demo planned |
| 7 | Polish and extra features | A10, A11, C6, C7, F8, F9, E5, E6 | Planned |

**Done means:** the story is merged into `main` through a pull request, its tests pass (`python manage.py test`), and it works from a clean clone and on the live site.

### Initiative, epics and user stories

We follow the structure from class: an initiative is broken into epics, and each epic into user stories written as **"As a [persona], I want to [...], so that [...]."** We use plain roles as the persona.

```
Initiative: Gaming Diary, a Letterboxd for video games
├── Epic A: Catalog (Celine)
├── Epic B: Accounts (Stephanie)
├── Epic C: Ratings and reviews (Celine + Stephanie)
├── Epic D: Front end (Katia)
├── Epic E: Project and delivery (whole team)
└── Epic F: Social features (Celine + Stephanie)
```

**Roles in our stories**

| Role | Who they are |
|---|---|
| Visitor | Anyone browsing the site, logged in or not |
| User | Someone with an account who rates and reviews games |
| Admin | The person who keeps the game catalog up to date |
| Developer on the team | One of the three of us building the site |

**Epic A: Catalog**

| ID | User story | Sprint | Owner | Status |
|---|---|---|---|---|
| A1 | As a developer on the team, I want shared Game, Genre and Platform models, so that all our pages use one data structure. | 1 | Celine | Done |
| A2 | As a visitor, I want to browse a list of games, so that I can discover something to play. | 1 | Celine | Done |
| A3 | As a visitor, I want to search games by title, so that I can quickly find a game I already know. | 1 | Celine | Done |
| A4 | As a visitor, I want to filter games by genre, platform and year, so that I only see games I can play and like. | 1 | Celine | Done |
| A5 | As an admin, I want a dashboard to add and edit games, so that the catalog stays up to date. | 1 | Celine | Done |
| A6 | As a developer on the team, I want one command that loads the same games for everyone, so that we all test with the same data. | 1 | Celine | Done |
| A7 | As a visitor, I want to sort games by title, rating and release year, so that I can find the best games faster. | 4 | Celine | Done |
| A8 | As a visitor, I want a bigger catalog with cover images, so that there is more to discover and the site looks real. | 5 | Celine | Done |
| A9 | As a visitor, I want every game to have a description, so that I know what a game is about before I rate it. | 5 | Celine | Done |
| A10 | As a visitor, I want to page through long game lists, so that the games page loads quickly. | 7 | Celine | Planned |
| A11 | As an admin, I want columns, filters and search in the admin dashboard, so that I can find and fix data quickly. | 7 | Celine | Planned |

**Epic B: Accounts**

| ID | User story | Sprint | Owner | Status |
|---|---|---|---|---|
| B1 | As a visitor, I want to sign up for an account, so that I can rate and review games. | 1 | Stephanie | Done |
| B2 | As a user, I want to log in and log out, so that my ratings are tied to me. | 1 | Stephanie | Done |
| B3 | As a new user, I want to see a confirmation message after signing up, so that I know my account was created. | 3 | Stephanie + Celine | Done |
| B4 | As a user, I want a public profile page that lists my reviews and ratings, so that others can see what I have played. | 5 | Celine | Done |
| B5 | As a user, I want to set a profile picture and bio, so that I can personalize my account. | 2 | Stephanie | Done |
| B6 | As a user, I want my profile picture to stay after the site is updated, so that I don't have to upload it again. | 5 | Celine | Done |

**Epic C: Ratings and reviews**

| ID | User story | Sprint | Owner | Status |
|---|---|---|---|---|
| C1 | As a user, I want to rate a game from 1 to 5, so that I can show how much I liked it. | 2 | Celine + Stephanie | Done |
| C2 | As a user, I want to write a short review with my rating, so that I can explain my opinion. | 2 | Celine + Stephanie | Done |
| C3 | As a visitor, I want to see average ratings on the game list and game page, so that I can tell which games are well liked. | 2 | Celine + Stephanie | Done |
| C4 | As a visitor, I want to see the most recent reviews on the home page, so that I can see what people are talking about. | 2 | Whole team | Done |
| C5 | As a user, I want a clickable star control for rating, so that rating feels quick and easy. | 4 | Stephanie | Done |
| C6 | As a user, I want to delete my own rating, review or reply, so that I can remove something I posted by mistake. | 5 | Stephanie | Done (editing already works by rating again) |
| C7 | As a user, I want to report a review, so that rude or spam reviews can be removed. | 6 | Stephanie | Done 
| C8 | As a admin, I need to be able to moderate reviews and messages when user reports it. | 7 | Stephanie | Done

**Epic D: Front end**

| ID | User story | Sprint | Owner | Status |
|---|---|---|---|---|
| D1 | As a visitor, I want a designed landing page and About page, so that I understand what the site is. | 1 | Katia | Done |
| D2 | As a developer on the team, I want the HTML pages turned into Django templates with a `static/` folder, so that the designed pages run inside the site. | 3 | Katia + Celine | Done |
| D3 | As a visitor, I want the game list, game page, login and signup pages to match the site design, so that the site feels like one product. | 4 | Katia + Celine | Done |
| D4 | As a visitor, I want the site to work on my phone, so that I can use it anywhere. | 4 | Katia + Celine | Done |

**Epic E: Project and delivery**

| ID | User story | Sprint | Owner | Status |
|---|---|---|---|---|
| E1 | As a developer on the team, I want one integrated project with shared URL names and rules, so that our three parts work together. | 2 | Celine | Done |
| E2 | As a developer on the team, I want automated tests for the main flows, so that we notice when one part breaks another. | 2 | Celine | Done (23 tests) |
| E3 | As a team member, I want the site deployed with an online database, so that anyone can use it and their data is saved. | 6 | Celine | Done |
| E4 | As a team member, I want a final demo and complete documentation, so that we can present our work. | 6 | Whole team | Planned |
| E5 | As a developer on the team, I want the site to redeploy automatically when we push to `main`, so that the live site is always up to date. | 7 | Celine | Planned |
| E6 | As a team member, I want the old standalone HTML and CSS files removed from the repo root, so that the code only has one version of each page. | 7 | Katia | Planned |

**Epic F: Social features**

| ID | User story | Sprint | Owner | Status |
|---|---|---|---|---|
| F1 | As a user, I want to follow other players, so that I can keep up with what they play. | 5 | Celine | Done |
| F2 | As a user, I want people who follow each other to be shown as friends, so that I can tell who my friends are. | 5 | Celine | Done |
| F3 | As a user, I want a feed of recent ratings, reviews and replies from the people I follow, so that I see my friends' activity in one place. | 5 | Celine | Done |
| F4 | As a visitor, I want to search for games and players from any page, so that I can find someone or something quickly. | 5 | Celine | Done |
| F5 | As a user, I want to like or dislike reviews, so that I can show which reviews I agree with. | 5 | Celine | Done |
| F6 | As a user, I want to reply to reviews, so that I can talk about a game with other players. | 5 | Celine | Done |
| F7 | As a visitor, I want to see profile pictures next to reviews and replies, so that I can tell who wrote them at a glance. | 5 | Celine | Done |
| F8 | As a user, I want to have option to direct message other players or create groups to chat with others. | 5 | Stephanie | Done
| F9 | As a user, I want notifications when someone follows me or replies to my review, so that I don't miss it. | 7 | Stephanie | Done |
| F10 | As a user, I want to block another player, so that I don't see their reviews or replies. | 7 | Stephanie | Done |

## How to run it

**Requirements:** Python 3.12 or newer and Git.

1. Clone the repo and open the folder in VS Code:
   ```
   git clone https://github.com/celinegiang/GameRatingsProj
   cd GameRatingsProj
   ```
2. Create and activate a virtual environment.

   Windows (PowerShell):
   ```
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```
   macOS / Linux / Codespaces:
   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```
3. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to a new file named `.env` and fill it in. Any random text works as `SECRET_KEY` locally. `RAWG_API_KEY` is only needed for step 6, and you can get a free key at https://rawg.io/apidocs.
5. Set up the database and load the starter games and demo reviews (use `python3` instead of `python` on macOS/Linux):
   ```
   python manage.py migrate
   python manage.py seed_games
   ```
6. (Optional) Import more games, covers and descriptions from RAWG:
   ```
   python manage.py import_games --count 120
   ```
7. (Optional) Create an admin login:
   ```
   python manage.py createsuperuser
   ```
8. Start the server:
   ```
   python manage.py runserver
   ```
9. Open http://127.0.0.1:8000/ for the home page, http://127.0.0.1:8000/games/ for the game catalog, or http://127.0.0.1:8000/admin/ for the admin dashboard.

To run the tests: `python manage.py test`

`db.sqlite3` and `.env` are not committed to Git. Every teammate builds their own database with `migrate` and `seed_games`, which gives everyone the same starter data. After pulling new code, run `python manage.py migrate` again in case the database changed.

## Pages

| URL | Name | What it shows | Owner |
|---|---|---|---|
| `/` | `home` | Landing page, popular games and the latest reviews | Front end + database |
| `/feed/` | `feed` | Logged-in home page: recent ratings, reviews and replies from people you follow, plus players to follow | Database + backend |
| `/search/?q=` | `search` | Search games and players | Database |
| `/users/<username>/` | `user_profile` | A player's public profile: picture, bio, followers, following, friends, reviews and a follow button | Backend |
| `/profile/` | `profile` | Edit your own username, email, bio and profile picture | Backend |
| `/messages/` | `inbox` | Direct message and group chat inbox listing active conversations | Backend |
| `/messages/new-group/` | `create_group` | Form to name a new group chat and invite members | Backend |
| `/messages/dm/<username>/` | `start_dm` | Finds or creates a 1-on-1 chat room with a player and redirects to it | Backend |
| `/messages/room/<id>/` | `chat_room` | Direct message or group chat thread to read, send, and report messages | Backend |
| `/notifications/` | `notifications` | In-app notifications feed for new followers, messages, and review replies (with navbar unread count) | Backend |
| `/about/` | `about` | About the site and the team | Front end |
| `/games/` | `game_list` | The game catalog with search, filters, sorting and average ratings | Database |
| `/games/<id>/` | `game_detail` | One game: cover, description, rating form, and reviews with likes, dislikes and replies, report, and delete buttons | Database + backend |
| `/accounts/signup/` | `signup` | Create an account | Backend |
| `/accounts/login/` | `login` | Log in (opens your feed afterwards) | Backend |
| `/accounts/logout/` | `logout` | Log out (POST) | Backend |
| `/admin/` | | Admin dashboard for adding and editing and moderating reported reviews and messages | Database |

Search, filters and sorting use URL parameters on `/games/`, for example `/games/?q=hades&genre=RPG&platform=PC&year=2020&sort=rating`:
`q` (title search), `genre`, `platform`, `year`, and `sort` (`title`, `-title`, `rating`, `-rating`, `most_rated`, `newest`, `oldest`).

## How the three parts connect

One Django project (`gamebox`) with two apps (`games` and `accounts`). Everyone should follow these conventions so the parts keep working together:

- **URL names:** use `{% url 'name' %}` in templates and `redirect('name')` in views, never hard-coded paths. The shared names are `home`, `feed`, `search`, `about`, `game_list`, `game_detail` (needs a game id), `user_profile` (needs a username), `profile`, `login`, `logout` and `signup`.
- **Users:** Django's built-in `User`. Anything that points at a user uses `settings.AUTH_USER_MODEL`.
- **Ratings and reviews** live in `games/models.py` (`Rating`, `Review`), not in `accounts`, because they belong to a game.
- **The rating rules** live in `games/services.py`. To save a rating, call `services.set_rating(user, game, score, review_text)`. To show average ratings, wrap a game queryset in `services.with_rating_stats(games)`, which adds `avg_rating` and `num_ratings`. Please don't re-implement these in views.
- **Social features:** `Follow` (in `accounts/models.py`) links a follower to the person they follow, and two people who follow each other are friends. `ReviewReaction` (like or dislike) and `ReviewReply` live in `games/models.py`. To show reviews with their counts, wrap them in `services.with_review_stats(reviews, request.user)`, which adds `likes`, `dislikes`, `reply_count` and `my_reaction`. `services.react(...)` and `services.add_reply(...)` save reactions and replies, and `services.activity_feed(user)` builds the feed.
- `Block` (in `accounts/models.py`) lets a user block another user, removing mutual follows, preventing direct messages, and hiding the blocked user's reviews and replies (`Block.hidden_user_ids(user)`).
- `ChatRoom`, `ChatMessage` and `MessageReport` (in `accounts/models.py`) power one-on-one direct messages, group chats, and message reporting.
- `Notification` (in `accounts/models.py`) tracks alerts for new followers, chat messages, and review replies, with `unread_count` and `hidden_user_ids` injected across all templates by `accounts/context_processors.py`.
- `ReviewReaction` (like or dislike), `ReviewReply` and `ReviewReport` live in `games/models.py`. To show reviews with their counts (and exclude blocked users), wrap them in `services.with_review_stats(reviews, request.user)`, which adds `likes`, `dislikes`, `reply_count` and `my_reaction`. `services.react(...)` and `services.add_reply(...)` save reactions and replies, and `services.activity_feed(user)` builds the feed.
- **Profile pictures** are saved in the database (`StoredFile`, through `accounts/storage.py`) instead of on disk, so they survive redeploys on Render. Large pictures are shrunk to 512 pixels.
- **Template variables:**
  - `home.html`: `popular_games` (with `avg_rating`, `num_ratings`), `recent_reviews` (with review stats)
  - `game_list.html`: `games` (each has `avg_rating`, `num_ratings`, `.genres.all`, `.platforms.all`), `genres`, `platforms`, `years`, `sort_options`, `q`, `genre`, `platform`, `year`, `sort`
  - `game_detail.html`: `game`, `form`, `user_rating`, `avg_rating`, `num_ratings`, `reviews` (with review stats)
  - `feed.html`: `activity` (items with `kind`, `user`, `game`, `time`, `object`), `following_count`, `suggestions`
  - `search.html`: `q`, `games`, `users`
  - `users/user_profile.html`: `person`, `followers`, `following`, `friends`, `is_following`, `follows_you`, `reviews`, `num_ratings`
- **Template locations:** project-wide pages go in `templates/` (`home.html`, `about.html`, `registration/`, `users/`), and catalog pages go in `games/templates/games/`. Every page extends `templates/base.html`, which holds the navigation bar, search box, messages and footer.
- **Styles:** all pages share `static/css/site.css`. Reusable pieces live in `templates/partials/` (game card, review card with likes and replies, avatar, user chip).

## Project structure

```
manage.py
requirements.txt          Python packages (Django, Pillow, requests, gunicorn, whitenoise, Postgres driver...)
build.sh                  Render build script (install, collectstatic, migrate, load and import games)
.env.example              Settings to copy into your own .env
static/css/site.css       Shared styles for every page
index.html, about.html,   Katia's original standalone pages, now replaced by the Django
style.css, aboutstyle.css templates (to be removed, see E6)
gamebox/                  Django settings and root URLs
accounts/
  models.py               Profile, Follow, StoredFile
  views.py                signup, profile editing, public profiles, follow, serving pictures
  storage.py              saves uploaded pictures in the database
templates/                base.html, home.html, about.html, registration/, users/, partials/
games/
  models.py               Genre, Platform, Game, Rating, Review, ReviewReaction, ReviewReply
  services.py             shared rating, review, reaction and feed logic
  forms.py                RatingForm (score 1-5 plus optional review text)
  admin.py                Admin dashboard setup
  views.py                home, about, feed, search, game_list, game_detail, review likes and replies
  urls.py                 URLs for the games app
  tests.py                tests for the catalog, sorting, imports, reactions, replies, search and feed
  data/
    games.json            The starter game catalog
    demo_reviews.json     Sample users and reviews for the home page
  management/commands/
    seed_games.py         Loads the starter games and demo reviews
    import_games.py       Imports popular games from RAWG and fills in missing covers and descriptions
  migrations/             Database changes generated by Django
  templates/games/        game_list.html, game_detail.html, feed.html, search.html
```

### Celine: Database

**Early prototype**
- Wrote a first C++ `GameRatings` class that stored 1-5 ratings per user per game and could add, update and look up ratings. It was later removed once the project moved to Django.

**Django catalog (database end)**
- **Project setup:** created the Django project and `games` app, added `.gitignore` and `requirements.txt`, and registered the app in settings.
- **Database models:** wrote the `Genre`, `Platform` and `Game` models, with many-to-many links from games to genres and platforms and unique titles and names.
- **Admin dashboard:** registered the models so data can be added and edited at `/admin/`.
- **Seed command:** `python manage.py seed_games` loads 10 starter games and demo reviews and is safe to rerun. It never erases covers or descriptions that were added later.
- **RAWG import:** `python manage.py import_games` imports popular games from the RAWG API, then fills in a cover image, description and developer for every game that is missing them. On the live site this gives 123 games.
- **Game list page:** `/games/` with title search, genre, platform and year filters, and sorting by title, rating, number of ratings and release year. Invalid input is ignored instead of crashing.

**Connecting the three parts**
- **Merged two Django projects into one:** brought the back end's `accounts` app and login/signup templates into the main project, set up the shared template folder, and merged the URL routes.
- **Rating and Review models:** one rating per user per game, enforced by the database, plus optional written reviews.
- **Shared rules in `services.py`:** every page uses the same logic for ratings, review stats and the feed.
- **Connected the front end:** turned Katia's landing and about pages into Django templates with one shared layout and stylesheet, and styled the games, game detail, login, signup and profile pages to match.

**Deployment**
- Moved secrets into environment variables, added Postgres support, static file serving and a build script, and deployed the site on Render.

**Social features**
- Public profiles, follows and friends, the activity feed, game and player search, likes, dislikes and replies on reviews, profile pictures on reviews, and saving profile pictures in the database.

### Stephanie: Back end

- **Signup:** a `register` view in `accounts/views.py` using Django's built-in `UserCreationForm`. After a successful signup it shows a success message and redirects to the login page.
- **Login and logout:** Django's built-in authentication views, mounted at `/accounts/`.
- **Profiles:** the `Profile` model with a bio and profile picture, and the profile editing page at `/profile/`.
- **Star rating:** the clickable 1-5 star control on the game page.
- **Templates:** the original login, signup and profile templates.
- **Direct Messaging & Group Chats:** a dedicated `/messages/` inbox, one-on-one direct messaging (`start_dm`), and multi-user group chats (`create_group`) with real-time conversation threads (`/messages/room/<id>/`).
-**Notifications System:** an in-app notifications feed (`/notifications/`) with a live navbar unread counter (`unread_count`) alerting users to new followers, direct/group messages, and review replies.
-**User Blocking:** the ability to block or unblock users from their public profile, automatically severing mutual follows, disabling direct messages, and hiding blocked users' reviews and replies.
-**Content Moderation & Review Deletion:** Added reporting tools for reviews (`ReviewReport`) and chat messages (`MessageReport`) with one-click moderation actions in Django Admin, plus review deletion for authors and staff.

**Social features**
- Profiles display message feature, supports direct messaging, create groups in messages tab, recieve notification for replies to reviews, groups chats or direct messages, allow users to report others for spam, rude comments, etc, allow users to block others


### Katia: Front end

- **Landing page:** the hero section, gallery row, banner and three feature cards, in a dark purple theme.
- **About page:** the layout and cards for "Indie Darlings", "AAA Blockbusters" and "Core Gameplay Features & Mechanics".
- **Now part of Django:** the landing page is `templates/home.html`, the about page is `templates/about.html`, and the two stylesheets were combined into `static/css/site.css`, which every page uses.

## Deployment

The site is live at **https://gaming-diary-l1e4.onrender.com**. It runs on Render with a Postgres database, so accounts, ratings, reviews, follows and profile pictures are saved online.

- **Local setup:** copy `.env.example` to `.env` and fill it in. `RAWG_API_KEY` is only needed to run `python manage.py import_games`.
- **Render web service:** runs `bash build.sh` to build and `gunicorn gamebox.wsgi` to start. Its environment variables are `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `RAWG_API_KEY`, and optionally `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL` and `DJANGO_SUPERUSER_PASSWORD` to create the admin login.
- **Each deploy:** installs packages, collects static files, applies migrations, loads the starter games, imports 120 popular games from RAWG, and fills in covers, descriptions and developers for any game still missing them. Later deploys only ask RAWG about games that still need details. If RAWG is down, the deploy still finishes with the games already saved.
- **Updating the live site:** Render is connected to the repo by its public link, so pushing to `main` does not redeploy by itself. In the Render dashboard, open the `gaming-diary` service and click **Manual Deploy**, then **Deploy latest commit**.
- **Limits of the free plan:** the site sleeps after 15 minutes without visits, so the first load takes about a minute. The free database expires on **January 4, 2027**, and Render deletes it then unless it is upgraded, which would remove all accounts and reviews.

## Working together

- Each person works on their own branch and merges into `main` through a pull request.
- After pulling, run `python manage.py migrate` and `python manage.py seed_games`.
- Run `python manage.py test` before opening a pull request.
- If two people create a migration at the same time, run `python manage.py makemigrations --merge`.
- Never commit `db.sqlite3`, `.env` or your virtual environment folder (all are in `.gitignore`).

## Planned next steps

These are the stories planned for sprint 7:

- **Catalog:** page through long game lists (A10) and add columns, filters and search to the admin dashboard (A11)
- **Reviews:** delete your own ratings, reviews and replies (C6), and report reviews (C7)
- **Social:** notifications for new followers and replies (F8), and blocking players (F9)
- **Delivery:** redeploy automatically when `main` changes (E5), remove the old standalone HTML and CSS files (E6), and prepare the final demo (E4)
- **Before January 4, 2027:** upgrade or recreate the free Render database, or export the data, so nothing is lost when it expires
