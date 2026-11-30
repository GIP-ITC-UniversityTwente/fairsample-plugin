# SPDX-License-Identifier: GPL-2.0-or-later
"""The start screen's list of recent studies. No Qt.

A list of {path, mode, name}, newest first, at most ``KEEP`` entries, kept by
the GUI as JSON text in QGIS's settings. A study that is opened again moves
to the top; a study whose file is gone is not shown.
"""
from __future__ import annotations

import json
import os

KEEP = 5
MODES = ("check", "plan")


def _norm(path) -> str:
    return os.path.normcase(os.path.abspath(str(path)))


def parse(text) -> list:
    """The stored list, or [] for anything that cannot be read."""
    try:
        items = json.loads(text) if text else []
    except (TypeError, ValueError):
        return []
    out = []
    for it in items if isinstance(items, list) else []:
        if (isinstance(it, dict) and it.get("path")
                and it.get("mode") in MODES):
            out.append({"path": str(it["path"]), "mode": it["mode"],
                        "name": str(it.get("name") or "")})
    return out


def dump(items) -> str:
    return json.dumps(items)


def add(items, path, mode, name, keep=KEEP) -> list:
    """A new list with ``path`` on top (removed from further down)."""
    key = _norm(path)
    rest = [it for it in items if _norm(it["path"]) != key]
    return ([{"path": os.path.abspath(str(path)), "mode": mode,
              "name": str(name or "")}] + rest)[:keep]


def existing(items, exists=os.path.exists) -> list:
    """Only the entries whose study file is still there."""
    return [it for it in items if exists(it["path"])]
