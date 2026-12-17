# SPDX-License-Identifier: GPL-2.0-or-later
"""core/lights against the clean fixture.

Run: python tests/core/test_lights.py (or pytest).
"""
import copy
import os
import pathlib
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import groups, lights, results  # noqa: E402

OUT = pathlib.Path(__file__).resolve().parents[1] / "fixtures" / "out"
REPORT = results.read_report(results.locate(OUT))


def states(report, axis="stratum"):
    return {(g.group, g.metric): g.state for g in lights.lights(report, axis)}


def test_one_light_per_group_and_metric():
    assert lights.axes(REPORT) == ["stratum"]
    assert [m["id"] for m in lights.metrics(REPORT)] == \
        ["omission", "commission"]
    assert states(REPORT) == {
        ("low", "omission"): lights.GREEN,
        ("high", "omission"): lights.AMBER,
        ("empty", "omission"): lights.UNINFORMATIVE,
        ("low", "commission"): lights.GREEN,
        ("high", "commission"): lights.GREEN,
        ("empty", "commission"): lights.UNINFORMATIVE,
    }


def test_table_side_by_side_no_combined_light():
    rows = lights.table(REPORT, "stratum")
    assert [g for g, _ in rows] == ["low", "high", "empty"]
    for _, cells in rows:
        assert set(cells) == {"omission", "commission"}
    high = dict(rows)["high"]["omission"]
    assert high.cell_text() == "34 % ±9"
    assert high.best_group == "low" and high.best_value == 0.21875
    assert dict(rows)["empty"]["omission"].cell_text() == "not enough data"


def test_uninformative_is_never_amber():
    for g in lights.lights(REPORT, "stratum"):
        if g.verdict == "uninformative":
            assert g.state == lights.UNINFORMATIVE != lights.AMBER


def test_sentences_from_templates():
    s = lights.sentences(REPORT, "stratum")
    assert s[0] == ("In high the dataset misses about 34 % of the buildings (±9). "
                    "That may be more than in low (22 %); more samples "
                    "would tell.")
    assert s[-1] == "For empty there were too few places to tell."
    assert lights.headline(REPORT, "stratum").startswith("No clear gap found")
    nxt = lights.next_steps(REPORT, "stratum")
    assert nxt == [
        "To find out whether the gap in high is real, add more sample "
        "places there.",
        "To learn about empty, add more sample places there."]


def test_clear_gap_is_red():
    rep = copy.deepcopy(REPORT)
    row = rep["headline"]["by_axis"]["stratum"]["commission"][1]
    row.update(value=0.2, halfwidth=0.05, verdict="clear_gap")
    assert states(rep)[("high", "commission")] == lights.RED
    assert states(rep)[("high", "omission")] == lights.AMBER  # unchanged
    s = lights.sentences(rep, "stratum")
    assert ("In high about 20 % of the buildings in the dataset are extra (±5). "
            "That is clearly more than in low (0 %).") in s
    assert lights.headline(rep, "stratum") == \
        "Not everywhere: too many extra buildings in high."
    assert lights.next_steps(rep, "stratum")[0].startswith(
        "Before relying on this dataset in high")


def test_plain_group_and_axis_names():
    rep = copy.deepcopy(REPORT)
    for rows in rep["headline"]["by_axis"]["stratum"].values():
        for r in rows:
            if r["group"] == "high":
                r["group"] = "res_highrise|city"
            if r.get("best_group") == "high":
                r["best_group"] = "res_highrise|city"
    row = rep["headline"]["by_axis"]["stratum"]["omission"]
    for r in row:
        if r["group"] == "res_highrise|city":
            r.update(verdict="clear_gap")
    text = " ".join(lights.sentences(rep, "stratum")
                    + lights.next_steps(rep, "stratum")
                    + [lights.headline(rep, "stratum")])
    assert "high-rise homes · city" in text and "res_highrise" not in text
    assert "too many missed buildings in high-rise homes · city" in text
    assert groups.axis_title("stratum") == "Sampling group"
    assert groups.axis_title("wealth_class") == "Wealth"


def test_overall_line_and_thin_wording():
    assert lights.overall(REPORT) == (
        "Overall, the dataset misses about 30 % of the buildings and about 0 % "
        "of the buildings in the dataset are extra.")
    rep = copy.deepcopy(REPORT)
    for m in rep["headline"]["metrics"]:
        m.pop("overall", None)
    assert lights.overall(rep) == ""
    rep = copy.deepcopy(REPORT)
    for r in rep["headline"]["by_axis"]["stratum"]["commission"]:
        if r["group"] == "empty":
            r["verdict"] = "no_gap"
    s = lights.sentences(rep, "stratum")
    assert ("For empty there were too few places to tell how many buildings "
            "the dataset misses.") in s, s


def test_every_group_thin():
    rep = copy.deepcopy(REPORT)
    for rows in rep["headline"]["by_axis"]["stratum"].values():
        for r in rows:
            r["verdict"] = "uninformative"
    assert lights.headline(rep, "stratum").startswith("Cannot tell yet")
    assert lights.sentences(rep, "stratum") == [
        "Every group had too few places to tell. This is not the same as "
        "low accuracy."]
    assert len(lights.next_steps(rep, "stratum")) == 1


def test_unknown_verdict_and_missing_axis():
    rep = copy.deepcopy(REPORT)
    rep["headline"]["by_axis"]["stratum"]["omission"][0]["verdict"] = "new"
    assert states(rep)[("low", "omission")] == lights.UNKNOWN
    try:
        lights.lights(REPORT, "wealth")
    except KeyError:
        pass
    else:
        raise AssertionError("missing axis accepted")


def test_legend():
    leg = dict(lights.legend(lights.materiality(REPORT)))
    assert "5 points" in leg[lights.AMBER]
    assert "not the same as low accuracy" in leg[lights.UNINFORMATIVE]


def test_response_lines_from_the_library_block():
    assert lights.response_lines({}, "stratum") == []
    assert lights.response_lines({"response": None}, "stratum") == []
    rep = {"response": {
        "n_sampled": 30, "n_answered": 25, "n_cant_tell": 5,
        "strata_without_answers": ["empty"],
        "by_stratum": [
            {"group": "low", "n_sampled": 10, "n_answered": 7,
             "n_cant_tell": 3},
            {"group": "high", "n_sampled": 10, "n_answered": 10,
             "n_cant_tell": 0},
            {"group": "empty", "n_sampled": 10, "n_answered": 0,
             "n_cant_tell": 10}],
        "by_axis": {"smod": [{"group": "urban", "n_sampled": 12,
                              "n_answered": 11, "n_cant_tell": 1}]}}}
    lines = lights.response_lines(rep, "stratum")
    assert lines[0].startswith("5 of 30 places could not be interpreted")
    assert "assume" in lines[0]
    assert "do not cover" in lines[1] and "empty" in lines[1]
    # only groups that lost places, and still have answers, get a line
    assert lines[2:] == ["low: 7 of 10 places answered."], lines
    assert lights.response_lines(rep, "smod")[2:] == [
        "urban: 11 of 12 places answered."]
    assert all("—" not in t and "’" not in t for t in lines)


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_") and callable(fn):
            fn()
            print("ok", name)
    print("ALL OK")
