# SPDX-License-Identifier: GPL-2.0-or-later
"""core/report_view against the clean fixture.

Run: python tests/core/test_report_view.py (or pytest).
"""
import os
import pathlib
import sys
import tempfile
from urllib.parse import unquote, urlparse

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import report_view, results  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "fixtures" / "out"


def test_prepare_html():
    res = results.locate(OUT)
    orig = res.report_html.read_text(encoding="utf-8")
    assert "data:image" in orig
    with tempfile.TemporaryDirectory() as tmp:
        html = report_view.prepare_html(res.report_html, tmp)
        assert "data:image" not in html
        files = sorted(pathlib.Path(tmp).iterdir())
        assert len(files) == orig.count('src="data:image')
        for f in files:
            assert f.suffix == ".svg" and f.read_bytes().lstrip()[:5] in (
                b"<?xml", b"<svg ")
        # every rewritten src points at an existing file
        import re
        for url in re.findall(r'src="(file:[^"]+)"', html):
            assert pathlib.Path(unquote(urlparse(url).path.lstrip("/"))
                                if os.name == "nt" else
                                unquote(urlparse(url).path)).is_file()
        # text is untouched
        assert "Fairness audit" in html
        # idempotent: second call reuses files
        assert report_view.prepare_html(res.report_html, tmp) == html


def test_base_url():
    assert report_view.base_url(OUT / "testburg_report.html").endswith("/out/")


if __name__ == "__main__":
    test_prepare_html()
    test_base_url()
    print("OK")
