# SPDX-License-Identifier: GPL-2.0-or-later
"""core/study_file: UTF-8 is read as is, UTF-16 gets a plain message.

Run: python tests/core/test_study_file.py (or pytest).
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import study_file  # noqa: E402

TEXT = "aoi:\n  name: Kigali – test\n"


def _read(data):
    fd, path = tempfile.mkstemp(suffix=".yaml")
    with os.fdopen(fd, "wb") as fh:
        fh.write(data)
    try:
        return study_file.read_text(path)
    finally:
        os.remove(path)


def test_utf8_and_bom():
    assert _read(TEXT.encode("utf-8")) == (TEXT, None)
    assert _read(TEXT.encode("utf-8-sig")) == (TEXT, None)


def test_utf16_is_shown_with_a_plain_problem():
    text, problem = _read(TEXT.encode("utf-16"))  # with BOM, like PS '>'
    assert text == TEXT and problem == study_file.UTF16_PROBLEM


def test_not_utf8():
    text, problem = _read(b"name: caf\xe9\n")
    assert "caf" in text and problem == study_file.NOT_TEXT_PROBLEM


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
    print("ALL OK")
