# vecrawler

A generic web scraper for experimenting with vector-based, RAG-like decision
making during the crawl. The goal is to let embeddings guide the crawler at
runtime, scoring and prioritizing which links to follow by semantic relevance
instead of fixed rules alone.

It pairs [Scrapy](https://scrapy.org/) with
[Django](https://www.djangoproject.com/). Crawlers are configured in the Django
admin (domains, link rules, throttling and the Ollama model per site), and one
generic spider turns each configuration into a crawl. Scraped pages are parsed
into structured records by a local [Ollama](https://ollama.com/) model and
stored in the database, building the corpus the vector-guided crawling draws on.

```bash
pip install vecrawler
```

It needs Python 3.12+. It's experimental: the crawl, config and LLM parsing
are in place, and the vector-based crawl decisions are the active work.

```{toctree}
:maxdepth: 2

usage
configuration
api
changelog
```
