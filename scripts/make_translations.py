# SPDX-License-Identifier: GPL-2.0-or-later
"""Translation files of the plugin: extract the strings, check/refresh the .ts
files, and compile .ts -> .qm.

    plugin/venv/Scripts/python scripts/make_translations.py extract   # print the source strings
    plugin/venv/Scripts/python scripts/make_translations.py update    # add new strings to the .ts files
    plugin/venv/Scripts/python scripts/make_translations.py release   # .ts -> .qm

English text is the key. Every user-visible string is written ``tr("...")`` (GUI,
``gui/i18n.py``), ``tr_noop("...")`` (constants translated later) or ``tr("...")``
from ``core/i18n.py`` (Qt-free core); all use the one context "FairSample".

``release`` uses ``lrelease`` when one is found (PATH, QGIS install, Qt tools).
Without one it writes the .qm with a small built-in writer (the plain
single-translation message format that ``QTranslator`` reads; no plural forms
are used by the plugin). The test ``tests/core/test_translations.py`` checks the .ts files.
"""
from __future__ import annotations

import argparse
import ast
import glob
import os
import shutil
import struct
import subprocess
import sys
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "fairsample_qgis")
I18N = os.path.join(PKG, "i18n")
CONTEXT = "FairSample"
LANGS = ("fr", "es", "pt", "nl")
MARKERS = ("tr", "tr_noop")
# Not user-visible; skipped by the extractor even if passed to tr().
FILE_STEM = "fairsample_qgis_"

LANG_NAMES = {"fr": "fr_FR", "es": "es_ES", "pt": "pt_PT", "nl": "nl_NL"}


def extract() -> dict:
    """{source string: [file:line, ...]} for every tr("...") / tr_noop("...")."""
    found: dict[str, list[str]] = {}
    for path in sorted(glob.glob(os.path.join(PKG, "**", "*.py"), recursive=True)):
        rel = os.path.relpath(path, ROOT).replace("\\", "/")
        with open(path, encoding="utf-8") as fh:
            tree = ast.parse(fh.read())
        for node in ast.walk(tree):
            if not (isinstance(node, ast.Call) and node.args):
                continue
            fn = node.func
            name = fn.id if isinstance(fn, ast.Name) else None
            arg = node.args[0]
            if name in MARKERS and isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                found.setdefault(arg.value, []).append("%s:%d" % (rel, node.lineno))
    return found


def ts_path(lang: str) -> str:
    return os.path.join(I18N, "%s%s.ts" % (FILE_STEM, lang))


def qm_path(lang: str) -> str:
    return os.path.join(I18N, "%s%s.qm" % (FILE_STEM, lang))


def read_ts(path: str) -> dict:
    """{source: (translation, type)} for the FairSample context."""
    out = {}
    root = ET.parse(path).getroot()
    for ctx in root.findall("context"):
        if ctx.findtext("name") != CONTEXT:
            continue
        for msg in ctx.findall("message"):
            tr = msg.find("translation")
            out[msg.findtext("source")] = (tr.text or "" if tr is not None else "",
                                           tr.get("type") if tr is not None else None)
    return out


def _esc(text: str) -> str:
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def write_ts(path: str, lang: str, entries: list, locations: dict) -> None:
    """entries: [(source, translation, type or None)] in source order."""
    lines = ['<?xml version="1.0" encoding="utf-8"?>',
             "<!DOCTYPE TS>",
             '<TS version="2.1" language="%s">' % LANG_NAMES[lang],
             "<context>",
             "    <name>%s</name>" % CONTEXT]
    for source, translation, kind in entries:
        lines.append("    <message>")
        for loc in locations.get(source, [])[:1]:
            f, n = loc.rsplit(":", 1)
            lines.append('        <location filename="../%s" line="%s"/>' % (f.split("/", 1)[1], n))
        lines.append("        <source>%s</source>" % _esc(source))
        attr = ' type="%s"' % kind if kind else ""
        lines.append("        <translation%s>%s</translation>" % (attr, _esc(translation)))
        lines.append("    </message>")
    lines += ["</context>", "</TS>", ""]
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))


def update() -> int:
    """Add strings that are new in the code to each .ts as unfinished (empty)
    entries and drop strings no longer in the code."""
    found = extract()
    for lang in LANGS:
        path = ts_path(lang)
        old = read_ts(path) if os.path.isfile(path) else {}
        entries = []
        for source in found:
            tr, kind = old.get(source, ("", "unfinished"))
            entries.append((source, tr, kind))
        write_ts(path, lang, entries, found)
        new = sum(1 for s in found if s not in old)
        print("%s: %d strings, %d new (unfinished)" % (os.path.basename(path), len(found), new))
    return 0


# ---- .qm writing -----------------------------------------------------------

def _elf_hash(data: bytes) -> int:
    h = 0
    for c in data:
        h = ((h << 4) + c) & 0xFFFFFFFF
        g = h & 0xF0000000
        if g:
            h ^= g >> 24
        h &= ~g & 0xFFFFFFFF
    return h


_MAGIC = bytes([0x3C, 0xB8, 0x64, 0x18, 0xCA, 0xEF, 0x9C, 0x95,
                0xCD, 0x21, 0x1C, 0xBF, 0x60, 0xA1, 0xBD, 0xDD])


def qm_bytes(pairs: list, language: str = "") -> bytes:
    """Qt .qm for [(source, translation)] in context "FairSample" (single forms)."""
    messages = bytearray()
    offsets = []
    ctx = CONTEXT.encode("utf-8")
    for source, translation in pairs:
        src = source.encode("utf-8")
        offsets.append((_elf_hash(src), len(messages)))
        tr16 = translation.encode("utf-16-be")
        messages += b"\x03" + struct.pack(">I", len(tr16)) + tr16
        messages += b"\x06" + struct.pack(">I", len(src)) + src
        messages += b"\x07" + struct.pack(">I", len(ctx)) + ctx
        messages += b"\x08" + struct.pack(">I", 0)
        messages += b"\x01"
    offsets.sort()
    hashes = b"".join(struct.pack(">II", h, o) for h, o in offsets)
    out = bytearray(_MAGIC)
    if language:
        lang = language.encode("utf-8")
        out += b"\xa7" + struct.pack(">I", len(lang)) + lang
    out += b"\x42" + struct.pack(">I", len(hashes)) + hashes
    out += b"\x69" + struct.pack(">I", len(messages)) + bytes(messages)
    return bytes(out)


def find_lrelease() -> str | None:
    found = shutil.which("lrelease") or shutil.which("lrelease-qt6")
    if found:
        return found
    pats = [r"C:\Program Files\QGIS*\apps\Qt6\bin\lrelease*.exe",
            r"C:\Program Files\QGIS*\bin\lrelease*.exe",
            r"C:\OSGeo4W*\apps\Qt6\bin\lrelease*.exe"]
    for pat in pats:
        hits = sorted(glob.glob(pat))
        if hits:
            return hits[-1]
    return None


def release() -> int:
    tool = find_lrelease()
    for lang in LANGS:
        src, dst = ts_path(lang), qm_path(lang)
        if tool:
            subprocess.run([tool, src, "-qm", dst], check=True, capture_output=True)
            how = "lrelease"
        else:
            pairs = [(s, t) for s, (t, kind) in read_ts(src).items() if t and kind != "unfinished"]
            with open(dst, "wb") as fh:
                fh.write(qm_bytes(pairs, LANG_NAMES[lang]))
            how = "built-in writer"
        print("%s: %s" % (os.path.basename(dst), how))
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("what", choices=("extract", "update", "release"))
    args = ap.parse_args(argv)
    sys.stdout.reconfigure(encoding="utf-8")
    if args.what == "extract":
        for s in extract():
            print(repr(s))
        return 0
    return update() if args.what == "update" else release()


if __name__ == "__main__":
    sys.exit(main())
