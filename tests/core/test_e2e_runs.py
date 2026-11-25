# SPDX-License-Identifier: GPL-2.0-or-later
"""End-to-end: the plugin's run_job with the REAL fairsample library.

SLOW (tens of seconds; needs the library's [geo,report] extras). Kept out of
the fast loop on purpose: run it on its own.
Uses only the local fixture (tests/fixtures: aoi.geojson, ref.gpkg, pred.gpkg),
no network. The fixture is copied to a temp folder and its out/ is removed, so
everything checked here was written by this run.

Run: plugin/venv/Scripts/python tests/core/test_e2e_runs.py
"""
import csv
import json
import os
import pathlib
import shutil
import sys
import tempfile
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import (design_view, exports, labels,  # noqa: E402
                                  results, run_job)

FIXTURES = pathlib.Path(__file__).resolve().parents[1] / "fixtures"


def fresh_copy():
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="fs_e2e_"))
    work = tmp / "fx"
    shutil.copytree(FIXTURES, work)
    shutil.rmtree(work / "out", ignore_errors=True)
    return tmp, work / "study.yaml"


def check_design(folder, name):
    res = results.locate(folder, name)
    assert res.design_gpkg and res.design_json and res.design_csv
    layers = results.gpkg_layers(res)
    assert layers["sample_tiles"].feature_count > 0
    assert layers["frame_tiles"].feature_count >= \
        layers["sample_tiles"].feature_count
    side = results.read_design(res)
    assert "+proj=laea" in results.design_crs(res)
    rows = results.read_design_csv(res)
    assert rows and {"unit_id", "x", "y", "stratum", "pi", "weight"} <= \
        set(rows[0])
    assert all(r["pi"] > 0 for r in rows)
    summ = design_view.summarise(side)
    assert summ.rows, "design summary has no strata rows"
    assert sum(r[2] for r in summ.rows if r[2] is not None) == len(rows)
    return res, rows


def test_all():
    tmp, study = fresh_copy()
    try:
        t0 = time.time()
        # --- design stage
        prog, lines = [], []
        r = run_job.execute(study, prog.append, lines.append, stage="design")
        assert r.ok, (r.message, lines[-5:])
        assert r.name == "testburg" and r.folder
        assert prog and prog == sorted(prog), "progress missing/not monotonic"
        assert lines, "log callback never called"
        folder = pathlib.Path(r.folder)
        if not folder.is_absolute():
            folder = study.parent / folder
        res, rows = check_design(folder, r.name)
        assert not res.has_report, "design stage must not write a report"
        print(f"design ok in {time.time() - t0:.1f}s, {len(rows)} tiles, "
              f"{len(prog)} progress calls")

        # --- full check
        t1 = time.time()
        prog2 = []
        r = run_job.execute(study, prog2.append, stage="run")
        assert r.ok, r.message
        assert prog2 and prog2[-1] > 0.9
        res, rows = check_design(folder, r.name)
        assert res.has_report and res.report_html
        rep = results.read_report(res)
        assert isinstance(rep, dict) and rep
        assert (folder / "testburg_report_groups.csv").is_file()
        keys = {e.key for e in exports.available(res)}
        assert {"groups_csv", "design_csv"} <= keys, keys
        for e in exports.available(res):
            dest = tmp / ("copy_" + e.default_name)
            exports.save_copy(e, dest)
            assert dest.stat().st_size == e.source.stat().st_size
        print(f"check ok in {time.time() - t1:.1f}s")

        # --- labels rejoin through the plugin's reader
        lab = tmp / "labels.csv"
        with open(lab, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["unit_id", "label"])
            for row in rows:
                w.writerow([row["unit_id"], 1])
        lr = labels.load(lab, res.design_csv)
        assert lr.ok, lr.message
        assert lr.n_missing == 0 and lr.n_tiles == len(rows), \
            (lr.n_missing, lr.n_tiles)
        print("labels ok")

        # --- cancel: plain outcome, no crash, nothing half-written
        tmp2, study2 = fresh_copy()
        try:
            r = run_job.execute(study2, is_canceled=lambda: True,
                                stage="run")
            assert r.cancelled and not r.ok, r
            assert r.message == run_job.CANCELLED_MSG
            out2 = study2.parent / "out"
            assert not out2.exists() or not list(out2.glob("*_report.json"))
            # cancel part-way: after the first progress event
            seen = []
            tmp3, study3 = fresh_copy()
            try:
                r = run_job.execute(study3, progress=seen.append,
                                    is_canceled=lambda: bool(seen),
                                    stage="run")
                assert r.cancelled or r.ok, r
                if r.cancelled:
                    assert r.message == run_job.CANCELLED_MSG
                print("cancel ok (mid-run cancelled=%s)" % r.cancelled)
            finally:
                shutil.rmtree(tmp3, ignore_errors=True)
        finally:
            shutil.rmtree(tmp2, ignore_errors=True)
        print(f"total {time.time() - t0:.1f}s")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    test_all()
    print("ALL PASSED")
