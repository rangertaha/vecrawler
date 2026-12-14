# Contributing

Bug reports and pull requests are welcome.

## Development

You need [uv](https://docs.astral.sh/uv/). Set up a virtualenv with every
extra and the dev tools:

```sh
git clone https://github.com/rangertaha/vecrawler.git
cd vecrawler
uv sync --all-extras
```

Run the same checks CI runs before opening a pull request:

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run python manage.py makemigrations --check --dry-run
uv run pytest -W error::DeprecationWarning
uv run pip-audit --skip-editable
uv run sphinx-build -W -b html docs docs/_build/html
```

## Pull requests

Keep a pull request to one change, add a test for any bug it fixes, and add a
line under `## [Unreleased]` in `CHANGELOG.md` for anything a user would notice.
