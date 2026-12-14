import pytest
from scrapy.http import HtmlResponse, Response, TextResponse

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
