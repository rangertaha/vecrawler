import os
from importlib.metadata import version as dist_version

import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vecrawler.config.settings")
django.setup()

project = "vecrawler"
author = "Rangertaha"
copyright = "2026, Rangertaha"
release = dist_version("vecrawler")
version = ".".join(release.split(".")[:2])

extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.viewcode",
]

source_suffix = {".md": "markdown", ".rst": "restructuredtext"}
exclude_patterns = ["_build"]
myst_heading_anchors = 3

autodoc_member_order = "bysource"
# Scrapy docstrings use roles only defined in its own docs.
autodoc_inherit_docstrings = False

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "django": (
        "https://docs.djangoproject.com/en/5.2/",
        "https://docs.djangoproject.com/en/5.2/_objects/",
    ),
    "scrapy": ("https://docs.scrapy.org/en/latest/", None),
}

html_theme = "furo"
html_title = f"vecrawler {release}"
