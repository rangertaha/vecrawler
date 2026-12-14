import pytest

from vecrawler.crawler.models import Crawler


@pytest.fixture
def crawler(db):
    cfg = Crawler.objects.create(name="Example Site", cache_enabled=False)
    cfg.domains.create(host="example.com", start_url="https://example.com/start")
    return cfg
