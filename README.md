# vecrawler

[![CI](https://github.com/rangertaha/vecrawler/actions/workflows/ci.yml/badge.svg)](https://github.com/rangertaha/vecrawler/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https://rangertaha.github.io/vecrawler/badges/coverage.json)](https://github.com/rangertaha/vecrawler/actions/workflows/ci.yml)
[![PyPI](https://img.shields.io/pypi/v/vecrawler)](https://pypi.org/project/vecrawler/)
[![Python](https://img.shields.io/pypi/pyversions/vecrawler)](https://pypi.org/project/vecrawler/)
[![Docs](https://img.shields.io/badge/docs-github%20pages-blue)](https://rangertaha.github.io/vecrawler/)
[![License](https://img.shields.io/github/license/rangertaha/vecrawler)](https://github.com/rangertaha/vecrawler/blob/main/LICENSE)
[![Docker pulls](https://img.shields.io/docker/pulls/rangertaha/vecrawler)](https://hub.docker.com/r/rangertaha/vecrawler)
[![Docker version](https://img.shields.io/docker/v/rangertaha/vecrawler?sort=semver&label=docker)](https://hub.docker.com/r/rangertaha/vecrawler)

A generic web scraper for experimenting with vector-based, RAG-like decision
making during the crawl. The aim is to let embeddings guide the crawler at
runtime, scoring and prioritizing which links to follow by semantic relevance
rather than fixed rules alone.

It pairs [Scrapy](https://scrapy.org/) with
[Django](https://www.djangoproject.com/): crawlers are configured in the Django
admin (domains, link rules, throttling and the Ollama model per site) and a
single generic spider turns each configuration into a crawl. Scraped pages are
parsed into structured records by a local [Ollama](https://ollama.com/) model
and stored back in the database, building the corpus that the vector-guided
crawling draws on.

It's experimental. The crawl, config and LLM parsing are in place; the
vector-based crawl decisions are the active area of work.

* Crawlers, allowed domains, seed URLs and `CrawlSpider` link rules are rows in
  the admin, with no spider code per site
* Each page is sent to a local Ollama model that returns structured JSON
  (title, summary, image, topics); if Ollama is down the raw fields are saved
* Extraction templates with XPath, CSS or regex props pull fields out of pages
* Rotating User-Agents, AutoThrottle, HTTP caching and `robots.txt` are on by
  default
* Every crawl also writes a timestamped CSV to `output/`

Docs: https://rangertaha.github.io/vecrawler/

## Requirements

* Python 3.12+
* [Ollama](https://ollama.com/) running locally (optional, crawls still save
  the raw data without it)

## Installation

```bash
pip install vecrawler
```

Add the `vectors` extra for scikit-learn, which the vector-based link scoring
builds on:

```bash
pip install "vecrawler[vectors]"
```

Then create the database and an admin user. The `vecrawler` command is
Django's `manage.py`, and it keeps `db.sqlite3` in the current folder.

```bash
vecrawler migrate
vecrawler createsuperuser
```

### Docker

The image runs the admin on port 8000 and keeps the database and crawl output
in `/data`:

```bash
docker run -d -p 8000:8000 -v vecrawler:/data -e VECRAWLER_SECRET_KEY=change-me rangertaha/vecrawler
docker run --rm -it -v vecrawler:/data -e VECRAWLER_SECRET_KEY=change-me rangertaha/vecrawler vecrawler createsuperuser
```

`VECRAWLER_SECRET_KEY` is required because the image runs with `DEBUG` off.
Set `VECRAWLER_ALLOWED_HOSTS` to reach it by a name or address other than
localhost.

`infra/docker-compose.yml` runs the admin with Redis and Splash:

```bash
docker compose -f infra/docker-compose.yml up -d
```

### From source

```bash
git clone https://github.com/rangertaha/vecrawler.git
cd vecrawler
uv sync --all-extras
uv run python manage.py migrate
```

## Usage

Start the admin and create a `Crawler` with at least one enabled `Domain`:

```bash
vecrawler runserver
# open http://127.0.0.1:8000/admin/
```

Optionally seed extraction templates for common page metadata (Open Graph,
Twitter Cards, schema.org, etc.):

```bash
vecrawler createmetadata
```

Run a crawl by crawler slug or name:

```bash
vecrawler runcrawler my-site

# Override the seed URL without editing the config
vecrawler runcrawler my-site --start-url https://example.com/section

# Override any Scrapy setting (repeatable)
vecrawler runcrawler my-site -s CLOSESPIDER_ITEMCOUNT=20
```

From a checkout you can also run the spider through Scrapy:

```bash
scrapy crawl generic -a config=my-site
```

In Docker, run the crawl in a second container on the same volume:

```bash
docker run --rm -v vecrawler:/data -e VECRAWLER_SECRET_KEY=change-me rangertaha/vecrawler vecrawler runcrawler my-site
```

Results are saved to the database (`item.Item`) and to a timestamped CSV in
`output/`.

## Configuration

Settings come from environment variables. The defaults are for local use.

| Variable | Default | Description |
|---|---|---|
| `VECRAWLER_DB` | `db.sqlite3` | SQLite database path |
| `VECRAWLER_SECRET_KEY` | development key | Django `SECRET_KEY`, required with `DEBUG` off |
| `VECRAWLER_DEBUG` | `true` | Django `DEBUG` (`false` in Docker) |
| `VECRAWLER_ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | Django `ALLOWED_HOSTS` |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama API base URL |
| `OLLAMA_MODEL` | `llama3.2` | Model used to parse pages |

The Ollama model can also be set per crawler (`Crawler.ollama_model`). See the
[configuration docs](https://rangertaha.github.io/vecrawler/configuration.html)
for the rest.

## Architecture

```
Django admin  ──►  Crawler config (Crawler, Domain, Rule, Item, Prop)
                          │
                          ▼
              runcrawler / scrapy crawl generic
                          │
                          ▼
                   GenericSpider  ──►  CleanFields ─► Duplicates ─► ItemSaver
                  (Scrapy crawl)                                       │
                                                          Ollama parse ┤
                                                                       ▼
                                                            item.Item (DB) + CSV
```

* `vecrawler/crawler`: crawler configuration, `Crawler`, `Domain`, `Rule` and
  the extraction templates `Item` (MPTT tree) and `Prop`
* `vecrawler/item`: scraped records; `Item.properties` is a JSON blob of the
  extracted and LLM-parsed fields
* `vecrawler/pipeline`: `Pipeline` and `Transform` definitions for ordered
  post-processing steps
* `vecrawler/spiders`, `pipelines.py`, `middlewares.py`, `settings.py`: the
  Scrapy project
* `vecrawler/config`: Django settings and urls

## TODO

* Vector-based, RAG-like link prioritization during the crawl
* Redis and Celery to distribute crawls and run post-processing (parsing,
  embedding, pipeline transforms) as async tasks
* Drive the Ollama prompts from the `Item` / `Prop` templates instead of one
  fixed prompt with hardcoded output keys
* Elasticsearch for querying and analyzing scraped data
* Better data cleaning: normalize and validate fields, strip boilerplate,
  dedupe across runs

## License

[MIT](https://github.com/rangertaha/vecrawler/blob/main/LICENSE)
