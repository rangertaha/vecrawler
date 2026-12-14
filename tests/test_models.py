import pytest

from vecrawler.crawler.models import Crawler, Prop
from vecrawler.crawler.models import Item as Template
from vecrawler.item.models import Item
from vecrawler.pipeline.models import Pipeline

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


def test_crawler_slug_from_name():
    cfg = Crawler.objects.create(name="My News Site")

    assert cfg.slug == "my-news-site"
    assert str(cfg) == "My News Site"


def test_domain_and_rule_str(crawler):
    rule = crawler.rules.create(allow="/news/")

    assert str(crawler.domains.get()) == "example.com"
    assert str(rule) == "/news/"
    assert str(crawler.rules.create()) == f"rule#{rule.pk + 1}"
    assert str(crawler.rules.create(name="named")) == "named"


def test_template_item_label_and_props():
    item = Template.objects.create(name="open graph")
    prop = item.props.create(name="images", data_type=Prop.DataType.URL, many=True)

    assert item.label == "Open Graph"
    assert str(item) == "open graph"
    assert str(Template.objects.create()).startswith("item #")
    assert str(prop) == "images: url[]"


def test_scraped_item_str():
    assert str(Item.objects.create(properties={"title": "T", "url": "u"})) == "T"
    assert str(Item.objects.create(properties={"url": "u"})) == "u"
    assert str(Item.objects.create()).startswith("item #")


def test_pipeline_slug_and_transform_str():
    pipeline = Pipeline.objects.create(name="Post Process")
    transform = pipeline.transforms.create(name="topics", order=2)

    assert pipeline.slug == "post-process"
    assert str(pipeline) == "Post Process"
    assert str(transform) == "2. topics"
