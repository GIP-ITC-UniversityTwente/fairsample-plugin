# SPDX-License-Identifier: GPL-2.0-or-later
"""core/results against the clean fixture.

Run: python tests/core/test_results.py (or pytest).
"""
import os
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import results  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "fixtures" / "out"


def raises(fn, *a):
    try:
        fn(*a)
    except results.ResultsError as exc:
        return str(exc)
    return None


def test_locate_single_run():
    res = results.locate(OUT)
    assert res.name == "testburg" and res.has_report
    assert res.design_gpkg and res.design_json and res.design_csv
    assert res.report_html


def test_locate_errors():
    assert "not found" in raises(results.locate, OUT / "nope")
    assert "No results named" in raises(results.locate, OUT, "other")
    empty = tempfile.mkdtemp()
    try:
        assert "No FairSample results" in raises(results.locate, empty)
    finally:
        shutil.rmtree(empty)


def test_several_runs_need_a_name():
    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        for n in ("a", "b"):
            (tmp / f"{n}_design.json").write_text("{}")
        assert "several runs" in raises(results.locate, tmp)
        assert results.locate(tmp, "a").name == "a"
        assert results.locate(tmp, "a").report_json is None
    finally:
        shutil.rmtree(tmp)


def test_design_sidecar_and_crs():
    res = results.locate(OUT)
    d = results.read_design(res)
    assert d["n_total"] == 30
    assert {s["stratum"] for s in d["strata"]} == {"empty", "high", "low"}
    assert "+proj=laea" in results.design_crs(res)


def test_report_has_both_metrics_side_by_side():
    rep = results.read_report(results.locate(OUT))
    ids = [m["id"] for m in rep["headline"]["metrics"]]
    assert ids == ["omission", "commission"]
    groups = rep["headline"]["by_axis"]["stratum"]
    assert set(groups) == {"omission", "commission"}
    assert "uninformative" in {g["verdict"] for g in groups["omission"]}


def test_design_csv_types():
    rows = results.read_design_csv(results.locate(OUT))
    assert len(rows) == 30 and isinstance(rows[0]["unit_id"], int)
    assert isinstance(rows[0]["x"], float)
    assert rows[0]["stratum"] in ("low", "high", "empty")


def test_gpkg_layers_without_geopandas():
    layers = results.gpkg_layers(results.locate(OUT))
    assert layers["frame_tiles"].feature_count == 156
    assert layers["sample_tiles"].feature_count == 30
    wkt = layers["sample_tiles"].crs_wkt
    assert wkt and "Lambert_Azimuthal_Equal_Area" in wkt
    assert layers["sample_tiles"].crs_auth is None  # local CRS, no EPSG


def test_missing_files_are_plain_errors():
    tmp = pathlib.Path(tempfile.mkdtemp())
    try:
        (tmp / "x_design.json").write_text("{not json")
        res = results.locate(tmp)
        assert "Cannot read" in raises(results.read_design, res)
        assert "report" in raises(results.read_report, res)
        assert "GeoPackage is missing" in raises(results.gpkg_layers, res)
        assert "CSV is missing" in raises(results.read_design_csv, res)
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("OK", name)
