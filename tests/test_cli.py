import os
import subprocess
import sys

from vecrawler import __version__, cli
from vecrawler.config import settings


def test_cli_runs_django_commands(monkeypatch, capsys):
    monkeypatch.delenv("SCRAPY_SETTINGS_MODULE", raising=False)

    cli.main(["vecrawler", "help"])

    out = capsys.readouterr().out
    assert "runcrawler" in out
    assert "createmetadata" in out
    assert os.environ["SCRAPY_SETTINGS_MODULE"] == "vecrawler.settings"


def test_version_matches_package_metadata():
    from importlib.metadata import version

    assert __version__ == version("vecrawler")


def test_env_helpers(monkeypatch):
    monkeypatch.setenv("FLAG", "Yes")
    monkeypatch.setenv("HOSTS", "a.example, b.example,,")

    assert settings._env_bool("FLAG", False) is True
    assert settings._env_bool("UNSET_FLAG", True) is True
    assert settings._env_list("HOSTS", "") == ["a.example", "b.example"]
    assert settings._env_list("UNSET_HOSTS", "x") == ["x"]


def test_secret_key_required_without_debug():
    env = {**os.environ, "VECRAWLER_DEBUG": "false"}
    env.pop("VECRAWLER_SECRET_KEY", None)
    code = "import vecrawler.config.settings"

    result = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)

    assert result.returncode != 0
    assert "Set VECRAWLER_SECRET_KEY" in result.stderr
