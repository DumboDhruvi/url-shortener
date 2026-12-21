# Changelog

All notable changes to **url-shortener** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-21

### Added
- **Click Tracking & Timestamps**: Added `clicks` and `created_at` fields on `ShortURL` with atomic `F('clicks') + 1` increments on redirect.
- **Custom Aliases & URL Validation**: Added `normalize_and_validate_url()` (blocks unsafe schemes like `javascript:`), `validate_custom_alias()` (reserved words + length/character checks), and cryptographically random `secrets.choice` codes in `shortner/utils.py`.
- **JSON API**: Added `POST /api/shorten/` and `GET /api/stats/<short_url>/`.
- **Modern Responsive UI**: Upgraded `shortner/templates/home.html` with copy-to-clipboard button, custom alias field, error banners, summary stats, and recent links table.
- **Environment-Based Settings**: Moved `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, and DB path to environment variables with `.env.example`.
- **Admin Registration**: Registered `ShortURL` in Django admin with search and readonly stats fields.
- **Tests & CI**: Added 8 offline Django tests in `shortner/tests.py` and `.github/workflows/ci.yml` (`ruff`, `manage.py check`, `makemigrations --check`, `manage.py test` on Python 3.11–3.12).

### Fixed
- Fixed `ShortURL.short_url` length mismatch (`max_length=5` while generating 6-char codes -> `max_length=32`).
- Removed duplicate `gen()` helper and star imports in `shortner/utils.py`.
- Removed duplicate unused `shortner/templates/shortner/home.html`.
- Replaced incomplete `readme.md` with comprehensive `README.md`.
