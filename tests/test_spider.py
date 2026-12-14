import pytest
from scrapy.crawler import Crawler
from scrapy.http import HtmlResponse, Response, TextResponse
from scrapy.settings import Settings

from vecrawler.spiders.generic import GenericSpider

pytestmark = pytest.mark.django_db

PAGE = b"""<html><head><title> Example </title>
<meta property="og:title" content="OG Example"></head>
<body><h1>Hello</h1><script>var x = 1;</script><p>World</p>
<a href="/about">About</a></body></html>"""


def html(url="https://example.com/start", body=PAGE):
    return HtmlResponse(url=url, body=body, encoding="utf-8")


def test_binary_responses_are_skipped(crawler):
    spider = GenericSpider(config="example-site")
    response = Response(url="https://example.com/report", body=b"%PDF-1.7\x00\x01")

    assert list(spider.parse_item(response)) == []


def test_plain_text_has_no_page_content(crawler):
    spider = GenericSpider(config="example-site")
    response = TextResponse(url="https://example.com/robots.txt", body=b"ok", encoding="utf-8")

    [item] = spider.parse_item(response)

    assert item == {"url": "https://example.com/robots.txt", "title": "", "content": ""}


def test_seed_page_is_parsed(crawler):
    spider = GenericSpider(config="example-site")

    [item] = spider.parse_start_url(html())

    assert item["url"] == "https://example.com/start"
    assert item["title"] == "Example"
    assert item["content"] == "Hello World About"


@pytest.mark.parametrize(
    "selector",
    [
        {"xpath": "//meta[@property="},
        {"css": "meta[["},
        {"css": "p::bogus"},
        {"css": "a:nth-child(x)"},
        {"regex": "(unclosed"},
    ],
)
def test_invalid_prop_selectors_are_skipped(crawler, selector, caplog):
    template = crawler.items.create(name="Broken", is_template=True)
    template.props.create(name="bad", **selector)
    template.props.create(name="og:title", xpath='//meta[@property="og:title"]/@content')

    spider = GenericSpider(config="example-site")
    [item] = spider.parse_item(html())

    assert item["og:title"] == "OG Example"
    assert "bad" not in item
    assert "Prop 'bad': invalid selector" in caplog.text


def test_start_url_host_is_allowed_without_port(crawler):
    spider = GenericSpider(config="example-site", start_url="http://localhost:8080/docs")

    assert spider.start_urls == ["http://localhost:8080/docs"]
    assert spider.allowed_domains == ["example.com", "localhost"]


def test_requires_a_config(db):
    with pytest.raises(ValueError, match="requires a Django crawler config"):
        GenericSpider()


def test_unknown_config(db):
    with pytest.raises(ValueError, match="No Django Crawler matches"):
        GenericSpider(config="missing")


def test_needs_an_enabled_domain(crawler):
    crawler.domains.update(enabled=False)

    with pytest.raises(ValueError, match="no enabled domains"):
        GenericSpider(config="example-site")


def test_start_urls_from_domains(crawler):
    crawler.domains.create(host="example.org")
    crawler.domains.create(host="example.net", start_url="https://example.com/start")

    spider = GenericSpider(config="example-site")

    assert spider.start_urls == ["https://example.com/start", "https://example.org"]
    assert spider.allowed_domains == ["example.com", "example.net", "example.org"]


def test_default_rule_follows_everything(crawler):
    spider = GenericSpider(config="example-site")

    [rule] = spider.rules
    assert rule.follow is True
    assert rule.callback == "parse_item"


def test_rules_from_config(crawler, caplog):
    crawler.rules.create(
        name="articles",
        allow=r"/articles/\d+",
        deny="(broken",
        allow_domains="example.com, cdn.example.com",
        deny_domains="ads.example.com",
        restrict_css="main",
        restrict_xpaths="//article",
        follow=False,
    )

    spider = GenericSpider(config="example-site")

    [rule] = spider.rules
    extractor = rule.link_extractor
    assert rule.follow is False
    assert [p.pattern for p in extractor.allow_res] == [r"/articles/\d+"]
    assert extractor.deny_res == []
    assert extractor.allow_domains == {"example.com", "cdn.example.com"}
    assert extractor.deny_domains == {"ads.example.com"}
    assert "invalid deny regex" in caplog.text


def test_followed_links_respect_rules(crawler):
    crawler.rules.create(allow="/about")
    spider = GenericSpider(config="example-site")

    requests = list(spider._requests_to_follow(html()))

    assert [r.url for r in requests if r] == ["https://example.com/about"]


def test_props_extract_fields(crawler):
    template = crawler.items.create(name="Meta", is_template=True)
    template.props.create(name="heading", css="h1::text")
    template.props.create(name="paragraphs", xpath="//p/text()", many=True)
    template.props.create(name="greeting", regex=r"Hel+o")
    template.props.create(name="words", regex=r"[A-Z][a-z]+ld", many=True)
    template.props.create(name="missing", css="h6::text")
    template.props.create(name="no-selector")
    other = crawler.items.create(name="Not a template")
    other.props.create(name="ignored", css="h1::text")

    spider = GenericSpider(config="example-site")
    [item] = spider.parse_item(html())

    assert item["heading"] == "Hello"
    assert item["paragraphs"] == ["World"]
    assert item["greeting"] == "Hello"
    assert item["words"] == ["World"]
    assert "missing" not in item
    assert "no-selector" not in item
    assert "ignored" not in item


def test_page_text_is_truncated(crawler):
    spider = GenericSpider(config="example-site")
    body = b"<html><body><p>" + b"x" * 9000 + b"</p></body></html>"

    [item] = spider.parse_item(html(body=body))

    assert len(item["content"]) == 8000


def test_crawler_settings_are_applied(crawler):
    crawler.download_delay = 1.5
    crawler.concurrent_requests = 3
    crawler.cache_enabled = True
    crawler.cache_expiration_secs = 60
    crawler.save()

    scrapy_crawler = Crawler(GenericSpider, Settings({"DOWNLOAD_DELAY": 9}))
    GenericSpider.from_crawler(scrapy_crawler, config="example-site")
    settings = scrapy_crawler.settings

    assert settings.getfloat("DOWNLOAD_DELAY") == 1.5
    assert settings.getint("CONCURRENT_REQUESTS_PER_DOMAIN") == 3
    assert settings.getbool("HTTPCACHE_ENABLED") is True
    assert settings.getint("HTTPCACHE_EXPIRATION_SECS") == 60


def test_command_line_settings_win(crawler):
    scrapy_crawler = Crawler(GenericSpider, Settings())
    scrapy_crawler.settings.set("DOWNLOAD_DELAY", 4, priority="cmdline")

    GenericSpider.from_crawler(scrapy_crawler, config="example-site")

    assert scrapy_crawler.settings.getfloat("DOWNLOAD_DELAY") == 4
