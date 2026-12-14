"""Scrapy settings for the vecrawler project.

See https://docs.scrapy.org/en/latest/topics/settings.html
"""

import random

BOT_NAME = "vecrawler"

SPIDER_MODULES = ["vecrawler.spiders"]
NEWSPIDER_MODULE = "vecrawler.spiders"

ADDONS: dict[str, int] = {}

# Pool of User-Agent strings rotated randomly per request by
# RandomUserAgentMiddleware (see DOWNLOADER_MIDDLEWARES below).
USER_AGENTS = [
    # Chrome (Windows / macOS / Linux)
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    # Firefox (Windows / macOS / Linux)
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:126.0) Gecko/20100101 Firefox/126.0",
    "Mozilla/5.0 (X11; Linux x86_64; rv:126.0) Gecko/20100101 Firefox/126.0",
    # Safari (macOS)
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    # Edge (Windows)
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36 Edg/125.0.0.0",
]

ROBOTSTXT_OBEY = True

# Randomized once per crawl so the traffic footprint differs each run.
CONCURRENT_REQUESTS = random.randint(8, 32)
CONCURRENT_REQUESTS_PER_DOMAIN = random.randint(4, CONCURRENT_REQUESTS)
DOWNLOAD_DELAY = round(random.uniform(0.5, 2.5), 2)
# The actual delay is a random value between 0.5 and 1.5 * DOWNLOAD_DELAY.
DOWNLOAD_DELAY_JITTER = 0.5

DOWNLOADER_MIDDLEWARES = {
    # Disable Scrapy's built-in UserAgentMiddleware so it doesn't overwrite
    # the random User-Agent.
    "scrapy.downloadermiddlewares.useragent.UserAgentMiddleware": None,
    "vecrawler.middlewares.RandomUserAgentMiddleware": 400,
}

# Clean fields, drop duplicates, then save an item.Item. Scraped output is also
# exported to CSV through FEEDS (see the spider's custom_settings).
ITEM_PIPELINES = {
    "vecrawler.pipelines.CleanFieldsPipeline": 100,
    "vecrawler.pipelines.DuplicatesPipeline": 200,
    "vecrawler.pipelines.ItemSaverPipeline": 300,
}

AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 5
AUTOTHROTTLE_MAX_DELAY = 60
AUTOTHROTTLE_TARGET_CONCURRENCY = 1.0
AUTOTHROTTLE_DEBUG = False

HTTPCACHE_ENABLED = True
# 0 = cached responses never expire; raise to e.g. 86400 for a 1-day TTL.
HTTPCACHE_EXPIRATION_SECS = 0
HTTPCACHE_DIR = "httpcache"
# Don't cache error responses so they get retried on the next run.
HTTPCACHE_IGNORE_HTTP_CODES = [400, 401, 403, 404, 408, 429, 500, 502, 503, 504]
HTTPCACHE_STORAGE = "scrapy.extensions.httpcache.FilesystemCacheStorage"
# Respect Cache-Control/Expires headers instead of caching everything.
HTTPCACHE_POLICY = "scrapy.extensions.httpcache.RFC2616Policy"

FEED_EXPORT_ENCODING = "utf-8"
