# SPDX-License-Identifier: GPL-2.0-or-later
"""The .ts translation files: python tests/core/test_translations.py (no QGIS).

Every .ts parses, holds exactly the strings the code marks with tr()/tr_noop(),
keeps the placeholders ({n}, %1, HTML tags) of the English text, has no entry
left unfinished or empty, and the compiled .qm files are present and current.
"""
import importlib.util
import os
import re
import sys
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, ROOT)

from fairsample_qgis.core import i18n  # noqa: E402

spec = importlib.util.spec_from_file_location(
    "make_translations", os.path.join(ROOT, "scripts", "make_translations.py"))
mt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mt)

PLACEHOLDER = re.compile(r"%\d+|%s|\{\w*\}|</?\w+[^>]*>")
CODE = mt.extract()


def entries(lang):
    root = ET.parse(mt.ts_path(lang)).getroot()
    assert root.get("language", "").startswith(lang), lang
    contexts = [c.findtext("name") for c in root.findall("context")]
    assert contexts == [mt.CONTEXT], contexts
    out = []
    for msg in root.find("context").findall("message"):
        tr = msg.find("translation")
        out.append((msg.findtext("source"), tr.text or "", tr.get("type")))
    return out


def test_languages_match_the_loader():
    assert tuple(mt.LANGS) == tuple(i18n.LANGUAGES) == ("fr", "es", "pt", "nl")
    assert i18n.language_for("pt_BR") == "pt"
    assert i18n.language_for("fr-CA") == "fr"
    assert i18n.language_for("NL") == "nl"
    assert i18n.language_for("en_GB") is None
    assert i18n.language_for("") is None and i18n.language_for(None) is None


def test_code_strings_are_found():
    assert len(CODE) > 250
    assert "Same number for every group" in CODE


def test_same_strings_as_the_code():
    for lang in mt.LANGS:
        sources = [s for s, _, _ in entries(lang)]
        assert len(sources) == len(set(sources)), lang + ": duplicate source"
        assert set(sources) == set(CODE), (
            lang, sorted(set(CODE) - set(sources))[:3], sorted(set(sources) - set(CODE))[:3])


def test_translations_are_finished_and_placeholders_match():
    for lang in mt.LANGS:
        for source, text, kind in entries(lang):
            assert kind is None, (lang, "unfinished", source[:40])
            assert text.strip(), (lang, "empty", source[:40])
            assert sorted(PLACEHOLDER.findall(source)) == sorted(PLACEHOLDER.findall(text)), \
                (lang, source[:50], text[:50])


def test_invariant_wording_is_kept():
    # "not enough data" has its own wording (never merged with the amber text),
    # and the colour legend has four distinct explanations (invariant #20).
    for lang in mt.LANGS:
        tr = {s: t for s, t, _ in entries(lang)}
        keys = ("no clear gap", "possible gap", "clear gap", "not enough data")
        assert len({tr[k] for k in keys}) == 4, lang
        for text in tr.values():
            assert "kappa" not in text.lower() and "fairness score" not in text.lower()


def test_qm_files_are_built_and_current():
    for lang in mt.LANGS:
        qm = mt.qm_path(lang)
        assert os.path.isfile(qm), qm + " is missing: run scripts/make_translations.py release"
        with open(qm, "rb") as fh:
            data = fh.read()
        assert data.startswith(bytes([0x3C, 0xB8, 0x64, 0x18])), qm
        # Every translation is stored as UTF-16BE inside the file.
        for source, text, _ in entries(lang):
            assert text.encode("utf-16-be") in data, (lang, source[:30])


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
    print("ALL OK")
