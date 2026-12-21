# URL Shortener

[![CI](https://github.com/DumboDhruvi/url-shortener/actions/workflows/ci.yml/badge.svg)](https://github.com/DumboDhruvi/url-shortener/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-3776AB.svg)](https://www.python.org/downloads/)
[![Django 5.1](https://img.shields.io/badge/Django-5.1-092E20.svg)](https://www.djangoproject.com/)

A clean, self-hosted **Django URL shortener** with cryptographic short-code generation, optional custom aliases, URL validation, atomic click tracking, a responsive web UI, and a lightweight JSON API.

---

## Features

- **Collision-Safe Short Codes**: Uses `secrets.choice` to generate unique 6-character alphanumeric codes.
- **Custom Aliases**: Optional 3–32 character aliases with reserved-word protection (`admin`, `api`, `static`).
- **URL Validation**: Normalizes bare domains (`example.com` → `https://example.com`) and rejects unsafe schemes (`javascript:`, `data:`, `file:`).
- **Deduplication**: Submitting an already-shortened URL without a custom alias returns its existing short link.
- **Atomic Click Tracking**: Increments hit counts using `F('clicks') + 1` on every redirect.
- **JSON API**: `POST /api/shorten/` and `GET /api/stats/<code>/` for programmatic access.
- **Responsive UI**: Dark-themed dashboard with one-click copy, inline validation feedback, and a recent links table.

---

## Project Structure

```text
url-shortener/
├── shortner/
│   ├── migrations/          # Database migrations (incl. clicks & created_at)
│   ├── templates/home.html  # Responsive web UI
│   ├── admin.py             # ShortURL admin registration
│   ├── models.py            # ShortURL model
│   ├── tests.py             # Offline Django TestCase suite
│   ├── urls.py              # Web & API routes
│   ├── utils.py             # Code generator & validators
│   └── views.py             # Web views & JSON API endpoints
├── url/
│   ├── settings.py          # Env-driven Django configuration
│   └── urls.py              # Root URL config
├── .github/workflows/ci.yml # CI pipeline (ruff + check + migrations + test)
├── manage.py
├── requirements.txt
├── .env.example
├── CHANGELOG.md
└── LICENSE
```

---

## Quickstart

```bash
git clone https://github.com/DumboDhruvi/url-shortener.git
cd url-shortener
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python manage.py migrate
python manage.py runserver
```

Visit [http://127.0.0.1:8000/](http://127.0.0.1:8000/).

---

## JSON API

### Shorten a URL

```bash
curl -X POST http://127.0.0.1:8000/api/shorten/ \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/article", "alias": "my-article"}'
```

Response (`201 Created`):

```json
{
  "short_code": "my-article",
  "short_url": "http://127.0.0.1:8000/my-article/",
  "original_url": "https://example.com/article",
  "clicks": 0,
  "created": true
}
```

### Get Link Stats

```bash
curl http://127.0.0.1:8000/api/stats/my-article/
```

---

## Configuration

| Variable | Default | Description |
| :--- | :--- | :--- |
| `DJANGO_SECRET_KEY` | dev fallback string | Secret key (always override in production). |
| `DJANGO_DEBUG` | `true` | Toggle Django debug mode (`true`/`false`). |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1,testserver` | Comma-separated allowed hostnames. |
| `DJANGO_DB_PATH` | `db.sqlite3` | Optional override path for SQLite database. |

---

## Running Tests & Lint

```bash
pip install ruff
ruff check --select E,F,W --ignore E501 shortner url manage.py
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test --verbosity=2
```

---

## Changelog & License

- Changelog: [CHANGELOG.md](CHANGELOG.md)
- License: [MIT License](LICENSE)
