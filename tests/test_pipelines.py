import json
from types import SimpleNamespace
from unittest import mock

import pytest
from scrapy.exceptions import DropItem

from vecrawler.item.models import Item
from vecrawler.pipelines import CleanFieldsPipeline, DuplicatesPipeline, ItemSaverPipeline


def test_clean_fields_strips_strings_only():
    item = {"title": "  Hello \n", "count": 3, "tags": [" a "]}

    assert CleanFieldsPipeline().process_item(item) == {
        "title": "Hello",
        "count": 3,
        "tags": [" a "],
    }


def test_duplicates_dropped_by_url():
    pipeline = DuplicatesPipeline()
    pipeline.process_item({"url": "https://example.com/a"})

    with pytest.raises(DropItem):
        pipeline.process_item({"url": "https://example.com/a"})
    assert pipeline.process_item({"url": "https://example.com/b"})


def test_items_without_url_are_kept():
    pipeline = DuplicatesPipeline()
    item = {"title": "no url"}

    assert pipeline.process_item(item) is item
    assert pipeline.process_item(item) is item


def make_saver(config=None):
    spider = SimpleNamespace(config=config, logger=mock.Mock())
    pipeline = ItemSaverPipeline.from_crawler(SimpleNamespace(spider=spider))
    pipeline.open_spider()
    return pipeline, spider


class FakeResponse:
    def __init__(self, body):
        self.body = body

    def read(self):
        return self.body

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


def ollama_reply(fields):
    return FakeResponse(json.dumps({"response": json.dumps(fields)}).encode())


@pytest.mark.django_db
def test_model_comes_from_crawler_then_env(monkeypatch):
    monkeypatch.setenv("OLLAMA_MODEL", "mistral")
    monkeypatch.setenv("OLLAMA_HOST", "http://ollama:11434/")

    pipeline, _ = make_saver(config=SimpleNamespace(ollama_model="qwen3"))
    assert pipeline.model == "qwen3"
    assert pipeline.host == "http://ollama:11434"

    pipeline, _ = make_saver(config=SimpleNamespace(ollama_model=""))
    assert pipeline.model == "mistral"

    monkeypatch.delenv("OLLAMA_MODEL")
    pipeline, _ = make_saver()
    assert pipeline.model == "llama3.2"


@pytest.mark.django_db
def test_saves_scraped_and_parsed_fields():
    pipeline, _ = make_saver()
    item = {"url": "https://example.com/a", "title": "Raw", "content": "page text"}

    with mock.patch("urllib.request.urlopen", return_value=ollama_reply({"summary": "S"})) as req:
        assert pipeline.process_item(item) is item

    sent = json.loads(req.call_args.args[0].data)
    assert sent["model"] == "llama3.2"
    assert "page text" in sent["prompt"]
    saved = Item.objects.get()
    assert saved.properties == {"url": "https://example.com/a", "title": "Raw", "summary": "S"}


@pytest.mark.django_db
def test_saves_raw_data_when_ollama_fails():
    pipeline, spider = make_saver()

    with mock.patch("urllib.request.urlopen", side_effect=OSError("refused")):
        pipeline.process_item({"url": "https://example.com/a", "content": "text"})

    assert Item.objects.get().properties == {"url": "https://example.com/a"}
    spider.logger.warning.assert_called_once()


@pytest.mark.django_db
def test_non_object_reply_is_ignored():
    pipeline, _ = make_saver()

    with mock.patch("urllib.request.urlopen", return_value=ollama_reply(["a", "b"])):
        pipeline.process_item({"url": "https://example.com/a", "content": "text"})

    assert Item.objects.get().properties == {"url": "https://example.com/a"}


@pytest.mark.django_db
def test_empty_content_skips_ollama():
    pipeline, _ = make_saver()

    with mock.patch("urllib.request.urlopen") as req:
        pipeline.process_item({"url": "https://example.com/a", "content": ""})

    req.assert_not_called()
    assert Item.objects.count() == 1
