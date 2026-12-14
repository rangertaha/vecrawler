from io import StringIO

import pytest
from django.core.management import call_command

from vecrawler.crawler.management.commands.createmetadata import METADATA
from vecrawler.crawler.models import Item, Prop

pytestmark = pytest.mark.django_db


def run():
    out = StringIO()
    call_command("createmetadata", stdout=out)
    return out.getvalue()


def test_creates_templates_and_props():
    output = run()

    assert Item.objects.filter(is_template=True).count() == len(METADATA)
    assert Prop.objects.count() == sum(len(fields) for fields in METADATA.values())
    og = Prop.objects.get(item__name="Facebook", name="og:title")
    assert og.xpath == '//meta[@property="og:title"]/@content'
    assert f"{len(METADATA)} new item(s)" in output


def test_rerun_updates_in_place():
    Item.objects.create(name="Facebook", is_template=False)
    run()
    Prop.objects.filter(name="og:title").update(xpath="//stale")

    output = run()

    assert Item.objects.count() == len(METADATA)
    assert Item.objects.get(name="Facebook").is_template is True
    assert Prop.objects.get(name="og:title").xpath == '//meta[@property="og:title"]/@content'
    assert "0 new item(s); 0 new prop(s)" in output
