from pathlib import Path

from vecrawler.spiders import generic


def test_relative_dir_kept_inside_a_project(monkeypatch):
    monkeypatch.setattr(generic, "closest_scrapy_cfg", lambda: "/src/scrapy.cfg")

    assert generic._cache_dir("httpcache") == "httpcache"


def test_relative_dir_resolved_without_scrapy_cfg(monkeypatch, tmp_path):
    monkeypatch.setattr(generic, "closest_scrapy_cfg", lambda: "")
    monkeypatch.chdir(tmp_path)

    assert generic._cache_dir("httpcache") == str(tmp_path / ".scrapy" / "httpcache")


def test_absolute_dir_unchanged(monkeypatch, tmp_path):
    monkeypatch.setattr(generic, "closest_scrapy_cfg", lambda: "")

    assert generic._cache_dir(str(tmp_path)) == str(Path(tmp_path))
