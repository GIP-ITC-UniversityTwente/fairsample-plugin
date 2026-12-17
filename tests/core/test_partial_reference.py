# SPDX-License-Identifier: GPL-2.0-or-later
"""Partial or zoned reference (library PR-11) in the plugin:
core.reference_coverage (step 2's question -> audit keys), core.partial_view
(Results without lights), core.digitise.fill_gaps (draw the missing places),
and one real run with the library: partial -> fill the gaps -> full audit.

The real run needs the library's [geo,report] extras (tens of seconds).
Run: plugin/venv/Scripts/python tests/core/test_partial_reference.py
"""
import json
import os
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import digitise as dg  # noqa: E402
from fairsample_qgis.core import exports, field_labels  # noqa: E402
from fairsample_qgis.core import map_reference as mr_core  # noqa: E402
from fairsample_qgis.core import partial_view as pv  # noqa: E402
from fairsample_qgis.core import reference_coverage as rc  # noqa: E402
from fairsample_qgis.core import results, run_job  # noqa: E402

FIX = pathlib.Path(__file__).resolve().parents[1] / "fixtures"


# ---- step 2: the question -> audit keys -------------------------------------
def test_asked_only_for_buildings_with_a_reference_file():
    assert rc.applies("instance", label_here=False)
    assert not rc.applies("instance", label_here=True)   # drawn here
    assert not rc.applies("semantic", label_here=False)
    assert not rc.applies("classification", label_here=False)


def test_check_names_the_missing_input():
    d = tempfile.mkdtemp()
    poly = os.path.join(d, "cov.gpkg")
    open(poly, "w").close()
    assert rc.check(rc.Coverage()) == ""
    assert "layer" in rc.check(rc.Coverage(rc.ZONES))
    assert "could not be found" in rc.check(
        rc.Coverage(rc.PARTIAL, os.path.join(d, "nope.gpkg"), "x"))
    assert "report prints it" in rc.check(rc.Coverage(rc.ZONES, poly, " "))
    assert rc.check(rc.Coverage(rc.PARTIAL, poly, "field team 2025")) == ""
    assert rc.check(rc.Coverage("most")) != ""


def test_build_writes_and_removes_the_keys():
    d = tempfile.mkdtemp()
    poly = os.path.join(d, "inputs", "cov.gpkg")
    own = os.path.join(d, "inputs", "labels.csv")
    audit = {"predicted": "p.gpkg", "reference": "r.gpkg",
             "reference_coverage": "zones", "coverage": "old.gpkg",
             "coverage_description": "old", "labels": "inputs/labels.csv"}
    full = rc.build(audit, rc.Coverage(), d)
    assert not set(rc._KEYS) & set(full)
    assert full["labels"] == "inputs/labels.csv"     # full keeps labels
    assert not set(rc._KEYS) & set(rc.build(audit, None, d))
    z = rc.build(audit, rc.Coverage(rc.ZONES, poly, " zones "), d, own)
    assert z["reference_coverage"] == "zones"
    assert z["coverage"] == "inputs/cov.gpkg"
    assert z["coverage_description"] == "zones"
    assert z["labels"] == "inputs/labels.csv"        # zones keeps labels
    p = rc.build(audit, rc.Coverage(rc.PARTIAL, poly, "d"), d, own)
    assert p["reference_coverage"] == "partial" and "labels" not in p
    other = dict(audit, labels="theirs.csv")
    p2 = rc.build(other, rc.Coverage(rc.PARTIAL, poly, "d"), d, own)
    assert p2["labels"] == "theirs.csv"   # not ours: the library says so
    assert audit["coverage"] == "old.gpkg"           # input not changed
    back = rc.from_audit(z, d)
    assert back == rc.Coverage(rc.ZONES, os.path.normpath(poly), "zones")
    assert rc.from_audit({}, d) == rc.Coverage()
    assert rc.from_audit({"reference_coverage": "bogus"}, d).mode == rc.FULL


def test_map_reference_carries_the_coverage():
    d = tempfile.mkdtemp()
    poly = os.path.join(d, "cov.gpkg")
    open(poly, "w").close()
    cov = rc.Coverage(rc.PARTIAL, poly, "field team")
    m = mr_core.MapReference("p.gpkg", "r.gpkg", "t", coverage=cov)
    out = mr_core.build_fields({"audit": {}}, m, study_dir=d)
    assert out["audit"]["reference_coverage"] == "partial"
    assert out["audit"]["coverage"] == "cov.gpkg"
    # drawn here: complete by construction, the keys go
    m2 = mr_core.MapReference("p.gpkg", "", "t", label_here=True,
                              coverage=cov)
    out2 = mr_core.build_fields(out, m2, study_dir=d)
    assert not set(rc._KEYS) & set(out2["audit"])
    # check_inputs asks for the description
    for f in ("p.gpkg", "r.gpkg"):
        open(os.path.join(d, f), "w").close()
    m3 = mr_core.MapReference(os.path.join(d, "p.gpkg"),
                              os.path.join(d, "r.gpkg"), "t",
                              coverage=rc.Coverage(rc.ZONES, poly, ""))
    assert "report prints it" in mr_core.check_inputs(m3)


def test_single_layer():
    import geopandas as gpd
    from shapely.geometry import box
    d = tempfile.mkdtemp()
    p = os.path.join(d, "two.gpkg")
    g = gpd.GeoDataFrame({"geometry": [box(0, 0, 1, 1)]}, crs="EPSG:3857")
    g.to_file(p, layer="a")
    assert rc.single_layer(p)
    g.to_file(p, layer="b")
    assert not rc.single_layer(p)
    assert not rc.single_layer(os.path.join(d, "missing.gpkg"))


# ---- Results: what is shown, from the report only ---------------------------
REPORT = {
    "reference_coverage": "partial",
    "coverage": {"description": "drawn 2025", "n_frame_tiles": 40,
                 "n_covered_tiles": 10, "area_share": 0.25},
    "representation": {"stratum": {
        "table": [{"group": "low", "pop": 30, "pop_share": 0.75,
                   "observed": 0, "obs_share": 0.0},
                  {"group": "high", "pop": 10, "pop_share": 0.25,
                   "observed": 10, "obs_share": 1.0}],
        "summary": {"empty_strata": ["low"],
                    "worst_represented_stratum": "low"}}},
    "descriptive": {"label": pv.NOT_AN_ESTIMATE, "by_axis": {"stratum": [
        {"group": "high", "tiles": 10, "omission_FNR": 0.2,
         "commission_FDR": float("nan"), "label": pv.NOT_AN_ESTIMATE}]}},
    "gap_plan": {"n_sampled": 8, "n_reference_already_there": 3,
                 "n_to_label": 5, "to_label_unit_ids": [4, 7, 9, 11, 12],
                 "by_axis": {"stratum": [
                     {"group": "low", "sampled": 5,
                      "reference_already_there": 0, "to_label": 5},
                     {"group": "high", "sampled": 3,
                      "reference_already_there": 3, "to_label": 0}]}},
}


def test_partial_view_reads_the_report_without_lights():
    assert pv.is_partial(REPORT) and not pv.is_partial({"headline": {}})
    assert not pv.is_partial(None)
    assert pv.axes(REPORT) == ["stratum"]
    b = pv.banner(REPORT)
    assert b.startswith("Not an audit.") and "10 of 40 places" in b
    assert "25 % of the area" in b and "drawn 2025" in b
    w = pv.where_rows(REPORT, "stratum")
    assert [(r.with_reference, pv.pct(r.area_share)) for r in w] == \
        [(0, "75 %"), (10, "25 %")]
    assert "no place with the reference" in \
        pv.where_lines(REPORT, "stratum")[0].lower()
    s = pv.shows_rows(REPORT, "stratum")[0]
    assert (s.places, pv.pct(s.omission), pv.pct(s.commission)) == \
        (10, "20 %", "-")                         # NaN shown as '-'
    assert s.label == pv.NOT_AN_ESTIMATE
    assert pv.gap(REPORT) == (5, 3, 8)
    assert pv.to_label_ids(REPORT) == ["4", "7", "9", "11", "12"]
    assert [g.to_label for g in pv.gap_rows(REPORT, "stratum")] == [5, 0]
    assert pv.gap_lines(REPORT)[0].startswith("5 of the 8 sampled places")
    done = dict(REPORT, gap_plan={"n_sampled": 8,
                                  "n_reference_already_there": 8,
                                  "n_to_label": 0})
    assert "The whole area" in pv.gap_lines(done)[0]
    # the sentences carry no traffic-light words
    text = " ".join([b] + pv.gap_lines(REPORT)
                    + pv.where_lines(REPORT, "stratum")).lower()
    for word in ("green", "amber", "red ", "clear gap", "score"):
        assert word not in text, word


def test_fill_gaps_refuses_what_it_cannot_do():
    d = tempfile.mkdtemp()
    for n in ("aoi.geojson", "pred.gpkg", "ref.gpkg", "study.yaml"):
        shutil.copy(FIX / n, d)
    shutil.copytree(FIX / "out", os.path.join(d, "out"))
    p = os.path.join(d, "study.yaml")
    r = dg.fill_gaps(p, [])
    assert not r.ok and "only some places" in r.message   # reference full


# ---- one real run: partial -> fill the gaps -> full audit -------------------
def _coverage_west_half(d):
    """A polygon over the west half of the AOI (its own CRS)."""
    import geopandas as gpd
    from shapely.geometry import box
    aoi = gpd.read_file(os.path.join(d, "aoi.geojson"))
    x0, y0, x1, y1 = aoi.total_bounds
    p = os.path.join(d, "inputs", "surveyed.gpkg")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    gpd.GeoDataFrame({"geometry": [box(x0, y0, (x0 + x1) / 2, y1)]},
                     crs=aoi.crs).to_file(p, layer="surveyed")
    return p


def _set_partial(p, cov):
    m = mr_core.read_saved(p)
    m.coverage = cov
    saved = mr_core.apply(p, m)
    assert saved.ok, saved.message


def _count_groups_from_the_dataset(p):
    import yaml
    with open(p, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    data["strata"]["from_counts"]["source"] = "predicted"
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh, sort_keys=False)


def test_partial_run_then_fill_the_gaps_then_full_audit():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="fs_partial_"))
    d = tmp / "fx"
    shutil.copytree(FIX, d)
    shutil.rmtree(d / "out", ignore_errors=True)
    p = str(d / "study.yaml")
    try:
        cov = rc.Coverage(rc.PARTIAL, _coverage_west_half(str(d)),
                          "surveyed by the test team")
        # the fixture counts its groups from the reference: refused, since
        # another reference file would give another sample
        _set_partial(p, cov)
        r0 = run_job.execute(p, lambda *_: None, lambda *_: None,
                             stage="run")
        assert r0.ok, r0.message
        rep0 = results.read_report(results.locate(d / "out", "testburg"))
        f0 = dg.fill_gaps(p, pv.to_label_ids(rep0))
        assert not f0.ok and "counted from your reference" in f0.message
        assert not os.path.exists(dg.reference_path(p))
        # groups counted from the dataset instead (as the Groups step's
        # layers, they do not depend on the reference); a new sample
        _count_groups_from_the_dataset(p)
        shutil.rmtree(d / "out")
        m = mr_core.read_saved(p)
        assert m.coverage == cov and not m.label_here
        assert rc.read(p) == rc.Coverage(
            rc.PARTIAL, os.path.normpath(cov.path), cov.description)
        assert rc.is_partial(p)

        lines = []
        r = run_job.execute(p, lambda *_: None, lines.append, stage="run")
        assert r.ok, (r.message, lines[-5:])
        res = results.locate(d / "out", "testburg")
        rep = results.read_report(res)
        assert pv.is_partial(rep) and "headline" not in rep
        todo, there, n = pv.gap(rep)
        assert n == 30 and todo + there == n and 0 < todo < n, (todo, n)
        assert len(pv.to_label_ids(rep)) == todo
        assert "gaps_csv" in [e.key for e in exports.available(res)]
        assert pv.where_rows(rep, "stratum")
        assert pv.banner(rep).startswith("Not an audit.")

        # draw the missing places in FairSample
        f = dg.fill_gaps(p, pv.to_label_ids(rep))
        assert f.ok, f.message
        assert dg.reference_state(p) == "this"
        assert rc.read(p) == rc.Coverage()                 # now full
        assert os.path.isfile(dg.reference_path(p))
        with open(d / "inputs" / "gap_fill.json", encoding="utf-8") as fh:
            kept = json.load(fh)
        assert kept["previous"]["reference_coverage"] == "partial"
        assert kept["previous"]["reference"] == "ref.gpkg"
        s = dg.open_session(p)
        k = s.summary_counts()
        assert k["unvisited"] == todo, k
        assert k["outlines"] + k["none"] == there, k
        why = dg.check_ready(p)
        assert why.startswith("Places not finished yet: " + str(todo)), why
        again = dg.fill_gaps(p, pv.to_label_ids(rep))   # twice: refused
        assert not again.ok

        # "draw" the rest: the copied fixture reference is complete, so the
        # outlines are already there; mark each place as the file says
        t = s.tally()
        for u in pv.to_label_ids(rep):
            if t.counts[u]:
                s.mark_done(u, t.counts[u])
            else:
                s.mark_none(u, 0)
        s.save()
        assert dg.check_ready(p) == ""

        r2 = run_job.execute(p, lambda *_: None, lines.append, stage="run")
        assert r2.ok, (r2.message, lines[-5:])
        rep2 = results.read_report(results.locate(d / "out", "testburg"))
        assert not pv.is_partial(rep2) and "headline" in rep2
        assert field_labels._audit(p)["labels"] == "inputs/labels.csv"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    n = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            n += 1
            print("ok", name)
    print(f"ALL OK ({n} tests)")
