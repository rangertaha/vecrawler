# Usage

## Installing

```bash
pip install vecrawler
```

Add the `vectors` extra for scikit-learn, which the planned vector-based link
scoring builds on:

```bash
pip install "vecrawler[vectors]"
```

The `vecrawler` command takes the same commands as Django's `manage.py`. Run it
from the folder you want the database (`db.sqlite3`) and crawl output in.

```bash
vecrawler migrate
vecrawler createsuperuser
```

## Configuring a crawler

Start the admin and add a `Crawler` with at least one enabled `Domain`:

```bash
vecrawler runserver
# open http://127.0.0.1:8000/admin/
```

A crawler has:

* domains, which become the spider's `allowed_domains`, with an optional seed
  URL each (`https://<host>` when it's blank)
* rules, each one a Scrapy `Rule` with a `LinkExtractor` (allow and deny
  regexes, allowed and denied domains, CSS or XPath regions to take links
  from). With no rules the spider follows every link and parses every page.
* throttling (delay and concurrency per domain), HTTP cache settings and the
  Ollama model used to parse pages

Extraction templates are `Item` rows flagged as templates, with `Prop` rows
that pull a field out of each page by XPath, CSS selector or regex. Link a
template to a crawler to use it. To seed templates for common page metadata
(Open Graph, Twitter Cards, schema.org, Dublin Core and microdata):

```bash
vecrawler createmetadata
```

## Running a crawl

By crawler slug or name:

```bash
vecrawler runcrawler my-site
```

Override the seed URL without editing the config:

```bash
vecrawler runcrawler my-site --start-url https://example.com/section
```

Override any Scrapy setting (repeatable). These win over the crawler's own
settings:

```bash
vecrawler runcrawler my-site -s CLOSESPIDER_ITEMCOUNT=20
```

From a checkout you can also run the spider through Scrapy:

```bash
scrapy crawl generic -a config=my-site
scrapy crawl generic -a config=my-site -a start_url=https://example.com/x
```

Each page is cleaned, de-duplicated by URL, sent to Ollama for structured
fields (title, summary, image, topics) and saved as an `item.Item`. If Ollama
isn't reachable the raw scraped fields are saved anyway. Every crawl also
writes a timestamped CSV to `output/`.

## Docker

The image serves the admin with gunicorn and keeps the database and crawl
output in the `/data` volume:

```bash
docker run -d -p 8000:8000 -v vecrawler:/data \
  -e VECRAWLER_SECRET_KEY=change-me rangertaha/vecrawler
docker run --rm -it -v vecrawler:/data -e VECRAWLER_SECRET_KEY=change-me \
  rangertaha/vecrawler vecrawler createsuperuser
```

The image runs with `DEBUG` off, so `VECRAWLER_SECRET_KEY` is required. It
only answers on localhost by default; set `VECRAWLER_ALLOWED_HOSTS` (for
example `-e VECRAWLER_ALLOWED_HOSTS=crawler.example.com`) to reach it by
another name or address.

Run a crawl in a second container on the same volume. Ollama on the host is
reached through the Docker host gateway:

```bash
docker run --rm -v vecrawler:/data -e VECRAWLER_SECRET_KEY=change-me \
  --add-host host.docker.internal:host-gateway \
  -e OLLAMA_HOST=http://host.docker.internal:11434 \
  rangertaha/vecrawler vecrawler runcrawler my-site
```

`infra/docker-compose.yml` runs the admin with Redis and Splash, and a crawler
service on demand:

```bash
docker compose -f infra/docker-compose.yml up -d
docker compose -f infra/docker-compose.yml run --rm crawler vecrawler runcrawler my-site
```
