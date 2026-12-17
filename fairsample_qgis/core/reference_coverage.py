# SPDX-License-Identifier: GPL-2.0-or-later
"""Check mode, step 2, Buildings with a reference file: how complete is the
reference? No Qt.

Field mapping (library PR-11, ``fairsample.coverage``):

* "The whole area"            -> ``audit.reference_coverage`` left out (full)
* "Complete in some zones"    -> ``reference_coverage: zones``
* "Only some places"          -> ``reference_coverage: partial``

with ``audit.coverage`` (a polygon file: where the reference is complete) and
``audit.coverage_description`` (printed in the report) for the last two.
The library restricts the frame to the zones, or, for ``partial``, writes a
report with no lights and the places still to label. Nothing is computed
here.

Only for Buildings with someone else's reference file: outlines drawn in
FairSample cover every sampled place by construction, and Damage and Land
cover are labelled at the sampled places (zones there would repeat the Area
step's "areas to keep").
"""
from __future__ import annotations

import os
from dataclasses import dataclass

FULL, ZONES, PARTIAL = "full", "zones", "partial"
MODES = (FULL, ZONES, PARTIAL)
TASK = "instance"
_KEYS = ("reference_coverage", "coverage", "coverage_description")


@dataclass
class Coverage:
    mode: str = FULL
    #: Polygon file of where the reference is complete (full path).
    path: str = ""
    description: str = ""


def applies(task, label_here) -> bool:
    """Is the question asked? Buildings with a reference file only."""
    return task == TASK and not label_here


def check(cov: Coverage) -> str:
    """The first missing input in plain words, or ''."""
    if cov.mode not in MODES:
        return "Choose how much of the area your reference covers."
    if cov.mode == FULL:
        return ""
    if not cov.path:
        return ("Choose the layer that shows where your reference is "
                "complete.")
    if not os.path.exists(cov.path):
        return f"The coverage file could not be found: {cov.path}"
    if not cov.description.strip():
        return ("Say where the reference is complete and who made it (for "
                "example 'outlines drawn by the 2025 field team in "
                "Nyarugenge'). The report prints it.")
    return ""


def single_layer(path) -> bool:
    """Does the GeoPackage hold one feature layer? The library reads a
    coverage file's first layer, so a layer of a bigger GeoPackage is
    written to a file of its own first."""
    import sqlite3
    try:
        uri = os.path.abspath(path).replace("\\", "/")
        con = sqlite3.connect(f"file:{uri}?mode=ro", uri=True)
        try:
            n = con.execute("SELECT COUNT(*) FROM gpkg_contents WHERE "
                            "data_type = 'features'").fetchone()[0]
        finally:
            con.close()
    except sqlite3.Error:
        return False
    return n == 1


def _rel(study_dir, p):
    try:
        return os.path.relpath(p, study_dir).replace("\\", "/")
    except ValueError:  # other drive
        return os.path.abspath(p).replace("\\", "/")


def build(audit: dict, cov: Coverage | None, study_dir=".",
          own_labels=None) -> dict:
    """A copy of the ``audit`` section with the coverage keys set. ``cov``
    None or FULL removes them (full is the library default). ``partial``
    also drops ``audit.labels`` when it is the plugin's own status table
    (``own_labels``): the library refuses labels with a partial reference."""
    out = dict(audit or {})
    for k in _KEYS:
        out.pop(k, None)
    if cov is None or cov.mode == FULL:
        return out
    out["reference_coverage"] = cov.mode
    out["coverage"] = _rel(study_dir, cov.path)
    out["coverage_description"] = cov.description.strip()
    if cov.mode == PARTIAL and own_labels and out.get("labels"):
        got = os.path.normcase(os.path.normpath(
            os.path.join(study_dir, str(out["labels"]))))
        if got == os.path.normcase(os.path.normpath(own_labels)):
            out.pop("labels")
    return out


def from_audit(audit: dict, study_dir=".") -> Coverage:
    """The saved setting (paths made full), FULL when none is saved."""
    audit = audit if isinstance(audit, dict) else {}
    mode = str(audit.get("reference_coverage") or FULL)
    path = audit.get("coverage")
    path = (os.path.normpath(os.path.join(study_dir, path.strip()))
            if isinstance(path, str) and path.strip() else "")
    desc = audit.get("coverage_description")
    return Coverage(mode if mode in MODES else FULL, path,
                    desc if isinstance(desc, str) else "")


def read(study_path) -> Coverage:
    """The study's saved setting."""
    from . import digitise
    data = digitise._data(study_path)
    return from_audit(data.get("audit") or {},
                      os.path.dirname(os.path.abspath(study_path)))


def is_partial(study_path) -> bool:
    return read(study_path).mode == PARTIAL
