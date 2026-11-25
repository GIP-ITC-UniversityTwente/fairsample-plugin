# SPDX-License-Identifier: GPL-2.0-or-later
"""core/sample_summary: what is set / missing, in plain words.

Run: python tests/core/test_sample_summary.py (or pytest).
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import sample_summary as ss  # noqa: E402

FULL = """
aoi: {path: inputs/kigali.gpkg, layer: area}
design: {audit_target: SAM3 roofs, task: instance, purpose: validation}
strata:
  layers:
    ghs_smod: {backend: ghsl, class_table: l1}
    ghs_built_c: {backend: ghsl, role: report}
budget: {n_total: 1176, method: equal}
"""


def _write(text, encoding="utf-8"):
    p = os.path.join(tempfile.mkdtemp(), "study.yaml")
    with open(p, "w", encoding=encoding) as fh:
        fh.write(text)
    return p


def test_ready():
    s = ss.summarise(_write(FULL))
    assert s.ready and s.reason == "" and len(s.items) == 4
    by = {i.label: i.text for i in s.items}
    assert "kigali.gpkg" in by["Area"] and "SAM3 roofs" in by["Product"]
    assert "1,176 places" in by["Size"] and "same number" in by["Size"]
    assert "results only" in by["Groups"]


def test_missing_lists_steps():
    s = ss.summarise(_write("design: {audit_target: ''}\nbudget: {n_total: 0}\n"))
    assert not s.ready
    assert [i.label for i in s.missing] == ["Area", "Product", "Groups",
                                            "Size"]
    assert "step 1" in s.reason and "step 4" in s.reason


def test_only_report_layers_is_missing_groups():
    s = ss.summarise(_write(FULL.replace("ghs_smod: {backend: ghsl, "
                                         "class_table: l1}",
                                         "x: {role: report}")
                            .replace("ghs_built_c: {backend: ghsl, "
                                     "role: report}", "")))
    assert [i.label for i in s.missing] == ["Groups"]


def test_auto_size_ok():
    s = ss.summarise(_write(FULL.replace("n_total: 1176", "n_total: auto")))
    assert s.ready


def test_unreadable_and_no_study():
    assert not ss.summarise(None).ready
    s = ss.summarise(_write("a: [", "utf-8"))
    assert not s.ready and "could not be read" in s.reason
    s = ss.summarise(_write(FULL, "utf-16"))
    assert not s.ready and "UTF-16" in s.reason


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
