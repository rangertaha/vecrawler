"""Runs a real crawl in a subprocess against a local HTTP server."""

import functools
import json
import os
import sqlite3
import subprocess
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

import pytest

PAGES = {
    "index.html": "<html><head><title>Home</title></head><body><p>Welcome</p>"
    '<a href="/about.html">About</a><a href="/report.pdf">Report</a></body></html>',
    "about.html": "<html><head><title>About</title></head><body><p>About us</p></body></html>",
}


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


@pytest.fixture
def site(tmp_path):
    root = tmp_path / "site"
    root.mkdir()
    for name, body in PAGES.items():
        (root / name).write_text(body)
    (root / "report.pdf").write_bytes(b"%PDF-1.7\x00\x01\x02")
    server = ThreadingHTTPServer(
        ("127.0.0.1", 0), functools.partial(QuietHandler, directory=str(root))
    )
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def vecrawler(cwd, env, *args):
    return subprocess.run(
        [sys.executable, "-m", "vecrawler.cli", *args],
        cwd=cwd,
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=True,
    )


def test_crawl_saves_every_page(site, tmp_path):
    work = tmp_path / "work"
    work.mkdir()
    env = {
        **os.environ,
        "VECRAWLER_DB": str(work / "db.sqlite3"),
        # Nothing listens on port 9, so the Ollama step fails fast.
        "OLLAMA_HOST": "http://127.0.0.1:9",
    }
    env.pop("DJANGO_SETTINGS_MODULE", None)
    env.pop("SCRAPY_SETTINGS_MODULE", None)

    vecrawler(work, env, "migrate", "-v0")
    vecrawler(
        work,
        env,
        "shell",
        "-c",
        "from vecrawler.crawler.models import Crawler;"
        "c = Crawler.objects.create(name='Local');"
        f"c.domains.create(host='127.0.0.1', start_url='{site}/index.html')",
    )
    result = vecrawler(work, env, "runcrawler", "local", "-s", "AUTOTHROTTLE_ENABLED=False")

    assert "Saved 2 item(s) from 'Local'" in result.stdout
    with sqlite3.connect(work / "db.sqlite3") as db:
        rows = [json.loads(r[0]) for r in db.execute("SELECT properties FROM item_item")]
    assert sorted((r["url"], r["title"]) for r in rows) == [
        (f"{site}/about.html", "About"),
        (f"{site}/index.html", "Home"),
    ]
    assert len(list((work / "output").glob("generic-*.csv"))) == 1
