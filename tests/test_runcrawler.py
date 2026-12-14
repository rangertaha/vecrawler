from io import StringIO
from unittest import mock

import pytest
from django.core.management import CommandError, call_command

from vecrawler.crawler.models import Item as Template
from vecrawler.item.models import Item

pytestmark = pytest.mark.django_db


class FakeProcess:
    """Stands in for CrawlerProcess; start() saves records like a crawl would."""

    instances: list["FakeProcess"] = []

    def __init__(self, settings, saves=2):
        self.settings = settings
        self.saves = saves
        self.crawls = []
        FakeProcess.instances.append(self)

    def crawl(self, name, **kwargs):
        self.crawls.append((name, kwargs))

    def start(self):
        for n in range(self.saves):
            Item.objects.create(properties={"url": f"https://example.com/{n}"})


@pytest.fixture
def process():
    FakeProcess.instances.clear()
    with mock.patch("scrapy.crawler.CrawlerProcess", FakeProcess):
        yield FakeProcess


def run(*args):
    out = StringIO()
    call_command("runcrawler", *args, stdout=out)
    return out.getvalue()


def test_reports_records_saved_during_the_run(crawler, process):
    Item.objects.create(properties={"url": "https://example.com/old"})
    template = Template.objects.create(name="Facebook", is_template=True)
    template.crawlers.add(crawler)

    output = run("example-site")

    assert "Saved 2 item(s) from 'Example Site'" in output


@pytest.mark.parametrize("value", ["CLOSESPIDER_ITEMCOUNT", "=20"])
def test_rejects_malformed_setting(crawler, process, value):
    with pytest.raises(CommandError, match="expected KEY=VALUE"):
        run("example-site", "-s", value)
    assert process.instances == []
