"""Render the weekly-digest PNG (1080x1080) from the SVG Jinja2 template.

Public entrypoint: ``render_weekly_digest(...)`` returns PNG bytes ready to
be sent via Telegram's ``send_photo`` (or as a link preview, see
``digest_image.sender``).

System libs required (Debian/Ubuntu): ``libcairo2``, ``libpango-1.0-0``,
``libpangocairo-1.0-0``, ``libgdk-pixbuf-2.0-0``, ``shared-mime-info``,
``fonts-dejavu-core``. macOS: ``brew install cairo pango``.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any

import cairosvg
from jinja2 import Environment, FileSystemLoader, select_autoescape

_TEMPLATES_DIR = Path(__file__).parent / "templates"
_TEMPLATE_NAME = "digest.svg"
_OUTPUT_SIZE = 1080  # square


def _env() -> Environment:
    return Environment(
        loader=FileSystemLoader(str(_TEMPLATES_DIR)),
        # autoescape=True is critical for XML-safe substitution: a job title
        # like "C++ <Senior>" must not break the SVG.
        autoescape=select_autoescape(default=True, default_for_string=True),
    )


def render_weekly_digest(
    week_number: int,
    date_range: str,
    vacancies: list[dict[str, Any]],
    total_offers: int,
    handle: str = "@vacancy_igaming",
) -> bytes:
    """Render the digest template with the supplied data and return PNG bytes.

    Each item in ``vacancies`` must have ``title`` and ``meta`` string keys.
    The template clips to the first 5 entries; passing fewer is fine — the
    remaining rows are simply omitted.
    """
    template = _env().get_template(_TEMPLATE_NAME)
    svg = template.render(
        week_number=week_number,
        date_range=date_range,
        vacancies=vacancies,
        total_offers=total_offers,
        handle=handle,
    )
    png: bytes = cairosvg.svg2png(
        bytestring=svg.encode("utf-8"),
        output_width=_OUTPUT_SIZE,
        output_height=_OUTPUT_SIZE,
    )
    return png
