# SPDX-License-Identifier: GPL-2.0-or-later
"""core/map_download against the real library (no network: the library's
plan/fetch are replaced where they would download).

Run: python tests/core/test_map_download.py (or pytest).
"""
import os
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample.strata import products as P  # noqa: E402

from fairsample_qgis.core import map_download as m  # noqa: E402

FIX = pathlib.Path(__file__).resolve().parents[1] / "fixtures"


def _study():
    d = tempfile.mkdtemp()
    for f in ("aoi.geojson", "study.yaml"):
        shutil.copy(FIX / f, d)
    return d, os.path.join(d, "study.yaml")


class _Swap:
    """Replace a library function for one test."""

    def __init__(self, name, fn):
        self.name, self.fn = name, fn

    def __enter__(self):
        self.old = getattr(P, self.name)
        setattr(P, self.name, self.fn)

    def __exit__(self, *exc):
        setattr(P, self.name, self.old)


def test_products_only_for_buildings():
    ids = [pid for pid, _ in m.products_for("instance")]
    assert ids == ["google_open_buildings_v3", "microsoft_buildings"], ids
    assert m.products_for("semantic") == []
    assert m.products_for("classification") == []


def test_fmt_size_and_path():
    assert m.fmt_size(None) == "size unknown"
    assert m.fmt_size(117_000_000) == "117 MB"
    assert m.fmt_size(2_000_000_000) == "2.0 GB"
    d, p = _study()
    assert m.map_path(p, "microsoft_buildings") == os.path.join(
        d, "inputs", "microsoft_buildings.gpkg")


def test_no_area_says_so():
    d = tempfile.mkdtemp()
    p = os.path.join(d, "study.yaml")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("design: {task: instance}\n")
    r = m.plan(p, "microsoft_buildings")
    assert not r.ok and r.message == m.NEEDS_AREA
    f = m.fetch(p, "microsoft_buildings")
    assert not f.ok and not f.cancelled and f.message == m.NEEDS_AREA


def test_plan_shows_size_and_warnings():
    d, p = _study()
    seen = {}

    def fake(product, aoi, **kw):
        seen["aoi"] = aoi
        return {"product": product, "title": "MS", "release": "2026-02-03",
                "tiles": [{"id": "1"}, {"id": "2"}],
                "total_bytes": 117_000_000, "licence": "ODbL",
                "attribution": "(c) Microsoft",
                "warnings": ["The map was released 2026-02-03."]}

    with _Swap("plan_map_download", fake):
        r = m.plan(p, "microsoft_buildings")
    assert r.ok, r.message
    assert seen["aoi"] == os.path.join(d, "aoi.geojson")
    assert (r.size, r.n_tiles, r.release) == ("117 MB", 2, "2026-02-03")
    assert r.warnings and r.plan["licence"] == "ODbL"


def test_plan_offline_and_no_data_are_plain():
    d, p = _study()

    def offline(*a, **kw):
        raise ConnectionError("urlopen error")

    def nodata(*a, **kw):
        raise ValueError("MS has no data over this area. Use your own map "
                         "file.")

    with _Swap("plan_map_download", offline):
        r = m.plan(p, "microsoft_buildings")
    assert not r.ok and r.message == m.OFFLINE
    with _Swap("plan_map_download", nodata):
        r = m.plan(p, "microsoft_buildings")
    assert not r.ok and "no data over this area" in r.message


def test_fetch_writes_into_inputs_and_keeps_product():
    d, p = _study()
    calls = []

    def fake(product, aoi, out=None, plan=None, log=None, progress=None,
             **kw):
        progress(0.5, "half")
        progress(1.0, "done")
        calls.append(out)
        return {"title": "MS", "n_buildings": 1234, "path": str(out),
                "notes": ["released"], "audit_target": product}

    got = []
    with _Swap("fetch_map", fake):
        f = m.fetch(p, "microsoft_buildings", progress=got.append)
    assert f.ok, f.message
    assert f.path == m.map_path(p, "microsoft_buildings") == str(calls[0])
    assert f.product == "microsoft_buildings" and f.n_buildings == 1234
    assert got == [0.5, 1.0] and f.notes == ["released"]
    assert "1,234 buildings" in f.message


def test_fetch_cancel_writes_nothing():
    d, p = _study()

    def fake(product, aoi, out=None, progress=None, **kw):
        progress(0.1, "start")
        raise AssertionError("not cancelled")

    with _Swap("fetch_map", fake):
        f = m.fetch(p, "microsoft_buildings", is_canceled=lambda: True)
    assert f.cancelled and not f.ok and "Nothing was saved" in f.message
    assert not os.path.exists(m.map_path(p, "microsoft_buildings"))


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
    print("ok")
