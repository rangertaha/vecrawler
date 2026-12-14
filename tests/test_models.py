import pytest

from vecrawler.crawler.models import Crawler

pytestmark = pytest.mark.django_db


def test_lookup_prefers_slug_over_another_crawlers_name():
    by_name = Crawler.objects.create(name="news", slug="daily-news")
    by_slug = Crawler.objects.create(name="Other", slug="news")

    assert Crawler.objects.get_by_slug_or_name("news") == by_slug
    assert Crawler.objects.get_by_slug_or_name("daily-news") == by_name


def test_lookup_falls_back_to_name():
    cfg = Crawler.objects.create(name="My Site")

    assert Crawler.objects.get_by_slug_or_name("My Site") == cfg


def test_lookup_raises_when_nothing_matches():
    with pytest.raises(Crawler.DoesNotExist):
        Crawler.objects.get_by_slug_or_name("missing")
