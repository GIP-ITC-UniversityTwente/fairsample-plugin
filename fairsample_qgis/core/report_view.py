# SPDX-License-Identifier: GPL-2.0-or-later
"""Prepare a run's report.html for an in-QGIS panel (ADR-11). No Qt.

QGIS does not ship a web engine on every platform, so the panel uses a
QTextBrowser. It cannot read ``data:`` image URIs, which the library embeds
for its charts, so they are written to files in a cache folder and the
``src`` attributes are rewritten to ``file:`` URLs. The report text and
numbers are passed through untouched.
"""
from __future__ import annotations

import base64
import hashlib
import pathlib
import re
import tempfile
import urllib.parse

_DATA_SRC = re.compile(
    r'src="data:(?P<mime>image/[a-z0-9.+-]+);base64,(?P<data>[A-Za-z0-9+/=\s]+)"')
_EXT = {"image/svg+xml": ".svg", "image/png": ".png", "image/jpeg": ".jpg",
        "image/gif": ".gif"}


def prepare_html(report_html, cache_dir=None) -> str:
    """Return the report's HTML with embedded images pointing at files."""
    report_html = pathlib.Path(report_html)
    html = report_html.read_text(encoding="utf-8")
    cache = pathlib.Path(cache_dir) if cache_dir else (
        pathlib.Path(tempfile.gettempdir()) / "fairsample_report_view")
    cache.mkdir(parents=True, exist_ok=True)

    def swap(m):
        raw = base64.b64decode(m.group("data"))
        digest = hashlib.sha1(raw).hexdigest()[:16]
        path = cache / (digest + _EXT.get(m.group("mime"), ".img"))
        if not path.is_file():
            path.write_bytes(raw)
        return 'src="%s"' % path.as_uri()

    return _DATA_SRC.sub(swap, html)


def base_url(report_html) -> str:
    """Folder URL for resolving any relative links in the report."""
    return urllib.parse.urljoin(
        pathlib.Path(report_html).resolve().as_uri(), ".")
