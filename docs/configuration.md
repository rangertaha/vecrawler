# Configuration

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `VECRAWLER_DB` | `db.sqlite3` | SQLite database path, relative to the working directory |
| `VECRAWLER_SECRET_KEY` | a development key | Django `SECRET_KEY`; required when `VECRAWLER_DEBUG` is off |
| `VECRAWLER_DEBUG` | `true` | Django `DEBUG` (`false` in the Docker image) |
| `VECRAWLER_ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | Comma-separated Django `ALLOWED_HOSTS` |
| `VECRAWLER_CSRF_TRUSTED_ORIGINS` | empty | Comma-separated origins, needed behind a proxy on another host |
| `OLLAMA_HOST` | `http://localhost:11434` | Ollama API base URL |
| `OLLAMA_MODEL` | `llama3.2` | Model used when the crawler doesn't set one |

## Crawler settings

These fields on a `Crawler` map to Scrapy settings for its crawls. Values
passed with `runcrawler -s` take precedence.

| Field | Scrapy setting |
|---|---|
| Delay | `DOWNLOAD_DELAY` |
| Concurrency | `CONCURRENT_REQUESTS_PER_DOMAIN` |
| Cache enabled | `HTTPCACHE_ENABLED` |
| Cache expiration | `HTTPCACHE_EXPIRATION_SECS` |
| Cache directory | `HTTPCACHE_DIR` |

A relative cache directory goes under `.scrapy/` next to `scrapy.cfg` in a
checkout, or in the working directory otherwise.

## Scrapy defaults

The project settings (`vecrawler.settings`) obey `robots.txt`, rotate
User-Agents per request, and turn on AutoThrottle and an RFC 2616 HTTP cache.
The global `CONCURRENT_REQUESTS` is picked at random for each crawl; the delay
and per-domain concurrency come from the crawler.
