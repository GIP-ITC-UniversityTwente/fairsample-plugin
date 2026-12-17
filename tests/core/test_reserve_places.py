# SPDX-License-Identifier: GPL-2.0-or-later
"""Reserve places (library PR-10) in the plugin: core.field_labels (the
"Could not reach this place" rule: reserves opened strictly in order),
core.budget_fields (``budget.reserve``), core.sample_summary (the draw guard
with reserves), core.lights (Results text), and one real run with the
library: draw with reserves -> a place not reached -> its reserve labelled
-> the audit counts it.

The real run needs the library's [geo,report] extras (tens of seconds).
Run: plugin/venv/Scripts/python tests/core/test_reserve_places.py
"""
import csv
import json
import os
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import budget_fields as bf  # noqa: E402
from fairsample_qgis.core import digitise as dg  # noqa: E402
from fairsample_qgis.core import field_labels as fl  # noqa: E402
from fairsample_qgis.core import lights, results, run_job  # noqa: E402
from fairsample_qgis.core import sample_summary as ss  # noqa: E402

FIX = pathlib.Path(__file__).resolve().parents[1] / "fixtures"


def _design(reserves=True, sidecar=True):
    """A small design: groups a (places 1-3) and b (4-5); reserves a: 10,
    11; b: 20."""
    d = tempfile.mkdtemp()
    p = os.path.join(d, "study.yaml")
    with open(p, "w", encoding="utf-8") as f:
        f.write("design: {task: classification}\n"
                "audit: {classes: [none, some]}\n")
    out = os.path.join(d, "x_design.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["unit_id", "x", "y", "stratum"])
        for u, g in ((1, "a"), (2, "a"), (3, "a"), (4, "b"), (5, "b")):
            w.writerow([u, u * 100, 0, g])
    if reserves:
        with open(os.path.join(d, "x_reserves.csv"), "w", newline="",
                  encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["unit_id", "x", "y", "stratum", "reserve_rank"])
            # written out of order: the rank decides
            for u, g, r in ((11, "a", 2), (10, "a", 1), (20, "b", 1)):
                w.writerow([u, u * 100, 0, g, r])
    with open(os.path.join(d, "x_design.json"), "w", encoding="utf-8") as f:
        json.dump({"reserve": {"share": 0.5, "n_reserves": 3}}
                  if sidecar else {}, f)
    return p, out


def _raises(fn, *a):
    try:
        fn(*a)
    except fl.FieldLabelError as exc:
        return str(exc)
    raise AssertionError("no refusal")


def test_reserves_are_read_in_rank_order():
    _p, out = _design()
    assert fl.reserves_csv(out).endswith("x_reserves.csv")
    strata, res = fl.read_reserves(out)
    assert strata == {"1": "a", "2": "a", "3": "a", "4": "b", "5": "b"}
    assert res == {"a": ["10", "11"], "b": ["20"]}
    # no file, or a file left from an earlier draw: no reserves
    assert fl.read_reserves(_design(reserves=False)[1]) == ({}, {})
    assert fl.read_reserves(_design(sidecar=False)[1]) == ({}, {})


def test_without_reserves_nothing_changes():
    p, out = _design(reserves=False)
    s = fl.open_session(p, out)
    assert not s.has_reserves
    assert s.mark_inaccessible("1") is None
    assert s.order == ["1", "2", "3", "4", "5"]
    assert s.export_status("1") == fl.STATUS_INACCESSIBLE


def test_not_reached_opens_the_next_reserve_strictly_in_order():
    p, out = _design()
    s = fl.open_session(p, out)
    assert s.has_reserves and s.order == ["1", "2", "3", "4", "5"]
    assert "not in the sample" in _raises(s.label, "10", "none")
    assert s.mark_inaccessible("4") == "20"          # group b's reserve
    assert s.order[-1] == "20" and s.reserve_rank("20") == 1
    assert s.group_of("20") == "b" and s.reserve_rank("4") == 0
    assert s.mark_inaccessible("5") is None          # b has none left
    assert s.mark_inaccessible("1") == "10"
    # a reserve that cannot be reached passes its turn on
    assert s.mark_inaccessible("10") == "11"
    assert s.order == ["1", "2", "3", "4", "5", "20", "10", "11"]
    assert s.reserves_used() == 3
    assert s.next_unfinished(0) == 1                 # not-reached skipped
    s.label("11", "some")
    # un-marking place 1 would close reserve 11, which is labelled: refused
    msg = _raises(s.label, "1", "none")
    assert "Reserve place 11" in msg and s.is_inaccessible("1")
    msg = _raises(s.skip, "10")
    assert "Clear it first" in msg
    s.clear("11")
    s.label("1", "none")                             # now allowed
    assert "11" not in s.order and s.is_inaccessible("10")
    # Can't tell is not a reason to open a reserve
    s.skip("2")
    assert s.order == ["1", "2", "3", "4", "5", "20", "10"]


def test_progress_and_export_keep_the_reserves():
    p, out = _design()
    s = fl.open_session(p, out)
    s.mark_inaccessible("1")
    s.label("10", "some")
    for u in ("2", "3", "4", "5"):
        s.label(u, "none")
    s.save()
    s2 = fl.open_session(p, out)
    assert s2.order == s.order and s2.labels == s.labels
    assert s2.is_inaccessible("1") and s2.opened == ["10"]
    assert s2.counts().remaining == 0
    dst = os.path.join(os.path.dirname(p), "labels.csv")
    assert fl.export_csv(s2, p, dst) == 5
    with open(dst, encoding="utf-8") as fh:
        rows = {r["unit_id"]: r for r in csv.DictReader(fh)}
    assert rows["1"]["status"] == "inaccessible" and rows["1"]["ref_label"] \
        == ""
    assert rows["10"]["status"] == "done" and rows["10"]["ref_label"] \
        == "some"
    assert "11" not in rows and "20" not in rows


def test_damaged_progress_is_put_right_on_load():
    p, out = _design()
    s = fl.open_session(p, out)
    s.mark_inaccessible("4")
    s.save()
    with open(s.path, encoding="utf-8") as fh:
        data = json.load(fh)
    data["reserves_opened"] = ["11", "20"]     # 11 opened without reason
    with open(s.path, "w", encoding="utf-8") as fh:
        json.dump(data, fh)
    s2 = fl.open_session(p, out)
    assert s2.opened == ["20"], s2.opened


def test_budget_reserve_field():
    d = os.path.join(tempfile.mkdtemp(), "fx")
    shutil.copytree(FIX, d)
    p = os.path.join(d, "study.yaml")
    f = bf.read_fields(p)
    assert f.reserve == 0.0
    f.reserve = 1.5
    assert bf.check_fields(f) == bf.NEEDS_RESERVE
    f.reserve = 0.2
    r = bf.apply_fields(p, f)
    assert r.ok, r.message
    assert bf.read_fields(p).reserve == 0.2
    f.reserve = 0
    assert bf.apply_fields(p, f).ok
    import yaml
    with open(p, encoding="utf-8") as fh:
        assert "reserve" not in yaml.safe_load(fh)["budget"]


def test_draw_guard_knows_the_reserve_draw_is_srs():
    d = tempfile.mkdtemp()
    p = os.path.join(d, "study.yaml")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("budget: {n_total: 10, select: lpm, reserve: 0.2}\n")
    with open(os.path.join(d, "x_design.json"), "w", encoding="utf-8") as fh:
        json.dump({"context": {}, "n_total": 10, "method": "srs",
                   "reserve": {"share": 0.2, "n_reserves": 2}}, fh)
    assert not ss._draw_changed(p, d, "x")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("budget: {n_total: 10, select: lpm, reserve: 0.3}\n")
    assert ss._draw_changed(p, d, "x")
    with open(p, "w", encoding="utf-8") as fh:
        fh.write("budget: {n_total: 10, select: lpm}\n")
    assert ss._draw_changed(p, d, "x")


def test_results_text_names_places_not_reached():
    rep = {"response": {
        "n_sampled": 30, "n_answered": 30, "n_cant_tell": 0,
        "n_inaccessible": 2, "n_reserves_used": 2,
        "by_stratum": [
            {"group": "low", "n_sampled": 10, "n_answered": 10,
             "n_cant_tell": 0, "n_inaccessible": 2, "n_reserves_used": 2},
            {"group": "high", "n_sampled": 20, "n_answered": 20,
             "n_cant_tell": 0, "n_inaccessible": 0, "n_reserves_used": 0}]}}
    out = lights.response_lines(rep, "stratum")
    assert out[0].startswith("2 of 30 places could not be reached. 2 "
                             "reserve places"), out
    assert any("(not reached 2, reserve places used 2)" in x for x in out)
    assert not any("high" in x for x in out)
    rep["response"].update(n_reserves_used=0)
    assert "No reserve place was used." in lights.response_lines(
        rep, "stratum")[0]


def test_real_run_with_a_place_not_reached():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="fs_reserve_"))
    d = tmp / "fx"
    shutil.copytree(FIX, d)
    shutil.rmtree(d / "out", ignore_errors=True)
    p = str(d / "study.yaml")
    try:
        import yaml
        with open(p, encoding="utf-8") as fh:
            data = yaml.safe_load(fh)
        # groups counted from the dataset: the reference file changes below
        data["strata"]["from_counts"]["source"] = "predicted"
        with open(p, "w", encoding="utf-8") as fh:
            yaml.safe_dump(data, fh, sort_keys=False)
        f = bf.read_fields(p)
        f.reserve = 0.3
        assert bf.apply_fields(p, f).ok
        lines = []
        r = run_job.execute(p, lambda *_: None, lines.append,
                            stage="design")
        assert r.ok, (r.message, lines[-5:])
        res = results.locate(d / "out", "testburg")
        assert os.path.isfile(d / "out" / "testburg_reserves.csv")
        assert "reserve places" in ss.existing_text(p)
        from fairsample_qgis.core import design_map
        dm = design_map.design_map(res)
        assert dm.reserves is not None and dm.reserves.feature_count > 0
        # outlines drawn here: copy the complete fixture reference over
        csv_path, side = dg.design_paths(p)
        crs, _size = dg.read_context(side)
        s = dg.open_session(p)
        assert s.has_reserves
        dg.copy_outlines(str(d / "ref.gpkg"), dg.reference_path(p), crs,
                         s.tiles)
        assert dg.apply_reference(p).ok
        s = dg.open_session(p)
        first = s.order[0]
        new = s.mark_inaccessible(first)
        assert new and s.group_of(new) == s.group_of(first)
        t = s.tally()
        for u in s.order:
            if s.is_inaccessible(u):
                continue
            if t.counts[u]:
                s.mark_done(u, t.counts[u])
            else:
                s.mark_none(u, 0)
        s.save()
        assert s.summary_counts()["inaccessible"] == 1
        assert dg.check_ready(p) == ""
        r2 = run_job.execute(p, lambda *_: None, lines.append, stage="run")
        assert r2.ok, (r2.message, lines[-5:])
        rep = results.read_report(results.locate(d / "out", "testburg"))
        resp = rep["response"]
        assert resp["n_inaccessible"] == 1 and resp["n_reserves_used"] == 1
        assert resp["inaccessible_unit_ids"] == [int(first)] or \
            [str(x) for x in resp["inaccessible_unit_ids"]] == [first]
        assert any("could not be reached" in x
                   for x in lights.response_lines(rep, "stratum"))
        with open(d / "inputs" / "labels.csv", encoding="utf-8") as fh:
            st = {r["unit_id"]: r["status"] for r in csv.DictReader(fh)}
        assert st[first] == "inaccessible" and st[new] in ("done",
                                                           "none_present")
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
