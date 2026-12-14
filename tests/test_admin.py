import pytest
from django.urls import reverse

from vecrawler.crawler.models import Item as Template
from vecrawler.item.models import Item

pytestmark = pytest.mark.django_db


@pytest.fixture
def template(crawler):
    item = Template.objects.create(name="Facebook", is_template=True)
    item.crawlers.add(crawler)
    item.props.create(name="og:title", xpath='//meta[@property="og:title"]/@content')
    return item


def test_index_lists_crawler_models_in_config_order(admin_client):
    response = admin_client.get(reverse("admin:index"))

    [app] = [a for a in response.context["app_list"] if a["app_label"] == "crawler"]
    names = [m["object_name"] for m in app["models"]]
    assert names == ["Crawler", "Domain", "Rule", "Item", "Prop"]


@pytest.mark.parametrize(
    "name",
    [
        "crawler_crawler",
        "crawler_domain",
        "crawler_rule",
        "crawler_item",
        "crawler_prop",
        "item_item",
        "pipeline_pipeline",
        "pipeline_transform",
    ],
)
def test_changelists_render(admin_client, template, name):
    Item.objects.create(properties={"title": "Page", "summary": "s" * 200}, type=template)
    Item.objects.create()

    response = admin_client.get(reverse(f"admin:{name}_changelist"))

    assert response.status_code == 200


def test_template_changelist_shows_crawlers_and_delete_link(admin_client, template):
    response = admin_client.get(reverse("admin:crawler_item_changelist"))
    body = response.content.decode()

    assert "Example Site" in body
    assert reverse("admin:crawler_item_delete", args=[template.pk]) in body


def test_template_change_page_links_props(admin_client, template):
    prop = template.props.get()

    response = admin_client.get(reverse("admin:crawler_item_change", args=[template.pk]))
    body = response.content.decode()

    assert reverse("admin:crawler_prop_change", args=[prop.pk]) in body
    assert f"{reverse('admin:crawler_prop_add')}?item={template.pk}" in body


def test_template_add_page(admin_client):
    response = admin_client.get(reverse("admin:crawler_item_add"))

    assert response.status_code == 200


def test_scraped_item_columns(admin_client):
    Item.objects.create(properties={"title": "Page", "summary": "s" * 200})

    body = admin_client.get(reverse("admin:item_item_changelist")).content.decode()

    assert "Page" in body
    assert "s" * 120 + "…" in body
