# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project uses
[Semantic Versioning](https://semver.org/).

## [Unreleased]

## [0.1.0] - 2026-12-14

First release on PyPI and Docker Hub.

### Changed

- The Django project and apps moved into the `vecrawler` package
  (`vecrawler.config`, `vecrawler.crawler`, `vecrawler.item`,
  `vecrawler.pipeline`). App labels are unchanged, so existing databases and
  migrations keep working. `python manage.py` and `scrapy crawl generic` still
  work from a checkout.
- Requires Python 3.12 or later. Packaging moved to `pyproject.toml` with a
  `uv.lock`; `requirements.txt` is gone.
- Django 5.2 LTS (5.2.20), Scrapy 2.20 and django-mptt 0.22.
- scikit-learn moved to the optional `vectors` extra.
- Settings are read from `VECRAWLER_SECRET_KEY`, `VECRAWLER_DEBUG`,
  `VECRAWLER_ALLOWED_HOSTS`, `VECRAWLER_CSRF_TRUSTED_ORIGINS` and
  `VECRAWLER_DB`. The database defaults to `db.sqlite3` in the working
  directory. `VECRAWLER_SECRET_KEY` is required when `VECRAWLER_DEBUG` is off.
- A crawler's throttling and HTTP cache settings apply to
  `scrapy crawl generic` too, not only `runcrawler`.
- One Docker image replaces `infra/Dockerfile.django` and
  `infra/Dockerfile.crawler`.

### Added

- `vecrawler` command (the same commands as `manage.py`).
- Docker image on Docker Hub, built for amd64 and arm64.
- Docs site, tests with coverage, CI, CodeQL and Dependabot.

### Removed

- Unused `django-mptt-admin` and `django-admin-autocomplete-filter`
  dependencies, and the unused Scrapy template middlewares, pipeline and item.

### Fixed

- `django-json-widget` was missing from the requirements, so a fresh install
  failed on startup.
- `runcrawler` printed the number of templates linked to the crawler instead
  of the records the crawl saved.
- Looking up a crawler crashed when its name was another crawler's slug.
- `runcrawler -s KEY` without `=VALUE` silently set an empty value.
- The seed pages were fetched but never parsed or saved.
- Binary responses (PDFs, images) crashed `parse_item`.
- A Prop with an invalid XPath, CSS selector or regex crashed every page.
- `--start-url` on a host with a port added `host:port` to
  `allowed_domains`, so links on that host were dropped as offsite.

[Unreleased]: https://github.com/rangertaha/vecrawler/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/rangertaha/vecrawler/releases/tag/v0.1.0
