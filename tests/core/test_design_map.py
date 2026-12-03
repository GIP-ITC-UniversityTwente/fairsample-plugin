# SPDX-License-Identifier: GPL-2.0-or-later
"""core/design_map against the clean fixture.

Run: python tests/core/test_design_map.py (or pytest).
"""
import os
import pathlib
import shutil
import sqlite3
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import design_map, results  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "fixtures" / "out"


def test_design_map():
    res = results.locate(OUT)
    dm = design_map.design_map(res)
    assert dm.group == "FairSample — testburg"
    assert dm.frame.name == "frame_tiles" and dm.sample.name == "sample_tiles"
    assert dm.frame.uri.endswith("testburg_design.gpkg|layername=frame_tiles")
    assert dm.frame.feature_count == 156 and dm.sample.feature_count == 30
    # CRS is the one stored in the file (a local LAEA, no authority code)
    assert "Lambert" in dm.frame.crs_wkt or "LAEA" in dm.frame.crs_wkt.upper()
    assert dm.frame.crs_wkt == dm.sample.crs_wkt
    assert dm.field == "stratum"
    # sample reads apart from the frame by strength and outline, not hue
    assert dm.sample_style.opacity > dm.frame_style.opacity
    assert dm.sample_style.outline_width > dm.frame_style.outline_width
    assert dm.sample_style.outline_colour != dm.frame_style.outline_colour
    banned = {"#4caf50", "#ffb300", "#e53935", "#9e9e9e", "#d7191c"}
    assert dm.sample_style.outline_colour.lower() not in banned


def test_categories_from_sidecar():
    cats = design_map.categories(results.locate(OUT))
    assert [c.value for c in cats] == ["empty", "high", "low"]
    assert cats[1].label == "high (10 of 64 places sampled)"
    assert design_map._count(2537) == "2,537"
    assert len({c.colour for c in cats}) == 3
    # never a traffic-light colour
    assert not {c.colour for c in cats} & {"#4caf50", "#ffb300", "#e53935",
                                           "#9e9e9e"}


def _copy():
    tmp = pathlib.Path(tempfile.mkdtemp())
    for p in OUT.glob("testburg_design.*"):
        shutil.copy(p, tmp / p.name)
    return tmp


def test_categories_without_sidecar():
    tmp = _copy()
    try:
        (tmp / "testburg_design.json").unlink()
        cats = design_map.categories(results.locate(tmp))
        assert [c.label for c in cats] == ["empty", "high", "low"]
    finally:
        shutil.rmtree(tmp)


def test_refuses_missing_crs():
    tmp = _copy()
    try:
        con = sqlite3.connect(tmp / "testburg_design.gpkg")
        con.execute("INSERT INTO gpkg_spatial_ref_sys VALUES "
                    "('none', 999999, 'NONE', 999999, 'undefined', NULL)")
        con.execute("UPDATE gpkg_contents SET srs_id = 999999 "
                    "WHERE table_name = 'frame_tiles'")
        con.commit()
        con.close()
        try:
            design_map.design_map(results.locate(tmp))
        except results.ResultsError as exc:
            assert "refusing to guess" in str(exc)
        else:
            raise AssertionError("expected ResultsError")
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
    print("test_design_map: OK")
