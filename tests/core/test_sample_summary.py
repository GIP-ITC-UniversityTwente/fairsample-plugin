# SPDX-License-Identifier: GPL-2.0-or-later
"""core/sample_summary: what is set / missing, in plain words.

Run: python tests/core/test_sample_summary.py (or pytest).
"""
import json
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


def _study_with_design(exts=("gpkg", "csv", "json", "geojson"), name="kg"):
    d = tempfile.mkdtemp()
    os.makedirs(os.path.join(d, "outputs"))
    sp = os.path.join(d, "study.yaml")
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write(FULL + f"output: {{dir: outputs, name: {name}}}\n")
    for x in exts:
        with open(os.path.join(d, "outputs", f"{name}_design.{x}"), "w") as fh:
            fh.write(x)
    return sp, os.path.join(d, "outputs")


def _touch_study(sp, delta):
    t = os.path.getmtime(sp) + delta
    os.utime(sp, (t, t))


def test_existing_none_and_unchanged_and_changed():
    assert not ss.existing_design(None).exists
    sp, out = _study_with_design(exts=("gpkg",))
    assert not ss.existing_design(sp).exists      # json missing
    sp, out = _study_with_design()
    _touch_study(sp, -100)
    ex = ss.existing_design(sp)
    assert ex.exists and not ex.changed and not ex.needs_warning
    assert len(ex.files) == 4
    _touch_study(sp, 200)
    assert ss.existing_design(sp).needs_warning


def _sidecar(out, **side):
    side = {"n_total": 1176, "method": "lpm", "strata": [{"n_h": 20}],
            "layer_versions": {"ghs_smod": {}, "ghs_built_c": {}},
            "context": {"task": "instance", "seed": 1}, **side}
    with open(os.path.join(out, "kg_design.json"), "w",
              encoding="utf-8") as fh:
        json.dump(side, fh)


def test_saved_draw_settings_ignore_other_edits():
    sp, out = _study_with_design()
    assert ss.save_draw_settings(sp, out, "kg")
    assert os.path.isfile(os.path.join(out, "kg_design.settings.json"))
    _touch_study(sp, 200)
    assert not ss.existing_design(sp).changed        # same settings
    with open(sp, "a", encoding="utf-8") as fh:
        fh.write("audit: {map: x.gpkg}\n")
    _touch_study(sp, 200)
    assert not ss.existing_design(sp).changed        # audit does not draw
    data = ss.draw_settings(sp)
    data["budget"] = {**(data.get("budget") or {}), "n_total": 999}
    with open(os.path.join(out, "kg_design.settings.json"), "w",
              encoding="utf-8") as fh:
        json.dump(data, fh)
    assert ss.existing_design(sp).changed            # the draw differs


def test_draw_guard_refuses_after_a_change():
    sp, out = _study_with_design()
    assert ss.save_draw_settings(sp, out, "kg")
    _touch_study(sp, 200)
    assert ss.draw_guard(sp) == ""
    with open(sp, encoding="utf-8") as fh:
        text = fh.read()
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write(text.replace("n_total: 1176", "n_total: 50"))
    _touch_study(sp, 200)
    assert ss.draw_guard(sp) == ss.DRAW_CHANGED
    assert ss.draw_guard(None) == ""
    # without the plugin's record the guard does not refuse (only warns)
    os.remove(os.path.join(out, "kg_design.settings.json"))
    assert ss.draw_guard(sp) == ""


def test_no_record_compares_with_sidecar():
    sp, out = _study_with_design()
    _sidecar(out)
    _touch_study(sp, 200)
    assert not ss.existing_design(sp).changed        # newer, same draw
    _sidecar(out, n_total=20)
    assert ss.existing_design(sp).changed
    _sidecar(out, layer_versions={"ghs_smod": {}})
    assert ss.existing_design(sp).changed
    _sidecar(out, context={"task": "semantic"})
    assert ss.existing_design(sp).changed


def test_existing_text():
    assert ss.existing_text(None) == ""
    sp, out = _study_with_design()
    with open(os.path.join(out, "kg_design.json"), "w",
              encoding="utf-8") as fh:
        fh.write('{"n_total": 441, "strata": [{"n_h": 1}, {"n_h": 2}]}')
    _touch_study(sp, -100)
    t = ss.existing_text(sp)
    assert "(kg: 2 groups, 441 places)" in t and "replaces it" in t, t
    _touch_study(sp, 200)
    assert "will ask before replacing" in ss.existing_text(sp)
    with open(os.path.join(out, "kg_design.json"), "w") as fh:
        fh.write("not json")
    assert "(kg)." in ss.existing_text(sp)


def test_archive_renames_all_and_picks_next_free():
    sp, out = _study_with_design()
    assert ss.archive_existing(sp) == "kg_v1"
    assert sorted(os.listdir(out)) == sorted(
        f"kg_v1_design.{x}" for x in ("gpkg", "csv", "json", "geojson"))
    for x in ("gpkg", "json"):
        with open(os.path.join(out, f"kg_design.{x}"), "w") as fh:
            fh.write("new")
    assert ss.archive_existing(sp) == "kg_v2"
    with open(os.path.join(out, "kg_v1_design.json")) as fh:
        assert fh.read() == "json"                # old archive untouched
    try:
        ss.archive_existing(sp)
        raise AssertionError("nothing left to archive")
    except ss.ArchiveError:
        pass


def test_archive_failure_leaves_everything():
    sp, out = _study_with_design()
    real = os.rename
    calls = []

    def flaky(a, b):
        calls.append(a)
        if len(calls) == 3:
            raise PermissionError(13, "in use", a)
        real(a, b)
    os.rename = flaky
    try:
        try:
            ss.archive_existing(sp)
            raise AssertionError("should fail")
        except ss.ArchiveError as exc:
            assert "Nothing was changed" in str(exc)
    finally:
        os.rename = real
    assert sorted(os.listdir(out)) == sorted(
        f"kg_design.{x}" for x in ("gpkg", "csv", "json", "geojson"))


REPORT = ("report.json", "report.html", "report_groups.csv",
          "report_tiles.geojson")


def _add_reports(out, name="kg"):
    for t in REPORT:
        with open(os.path.join(out, f"{name}_{t}"), "w") as fh:
            fh.write(t)
    with open(os.path.join(out, "labels.csv"), "w") as fh:
        fh.write("mine")


def test_archive_includes_report_with_same_n():
    sp, out = _study_with_design()
    _add_reports(out)
    # v1 is taken by a report file only: design and report must both use v2
    with open(os.path.join(out, "kg_v1_report.html"), "w") as fh:
        fh.write("old")
    assert ss.archive_existing(sp) == "kg_v2"
    assert sorted(os.listdir(out)) == sorted(
        ["kg_v1_report.html", "labels.csv"]
        + [f"kg_v2_design.{x}" for x in ("gpkg", "csv", "json", "geojson")]
        + [f"kg_v2_{t}" for t in REPORT])


def test_archive_report_failure_undoes_design():
    sp, out = _study_with_design()
    _add_reports(out)
    before = sorted(os.listdir(out))
    real = os.rename

    def flaky(a, b):
        if a.endswith("kg_report.html"):
            raise PermissionError(13, "in use", a)
        real(a, b)
    os.rename = flaky
    try:
        try:
            ss.archive_existing(sp)
            raise AssertionError("should fail")
        except ss.ArchiveError as exc:
            assert "kg_report.html may be open" in str(exc)
            assert "Nothing was changed" in str(exc)
    finally:
        os.rename = real
    assert sorted(os.listdir(out)) == before


if __name__ == "__main__":
    for n, f in list(globals().items()):
        if n.startswith("test_"):
            f()
    print("ok")
