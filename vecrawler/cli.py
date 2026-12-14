"""``vecrawler`` command: Django's manage.py for the vecrawler project."""

import os
import sys


def main(argv: list[str] | None = None) -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "vecrawler.config.settings")
    # Lets runcrawler find the Scrapy settings without a scrapy.cfg in the
    # working directory, e.g. when installed from PyPI.
    os.environ.setdefault("SCRAPY_SETTINGS_MODULE", "vecrawler.settings")

    from django.core.management import execute_from_command_line

    execute_from_command_line(argv if argv is not None else sys.argv)


if __name__ == "__main__":
    main()
