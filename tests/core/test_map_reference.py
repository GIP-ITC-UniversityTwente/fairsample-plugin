# SPDX-License-Identifier: GPL-2.0-or-later
"""core/map_reference against the real library and tests/fixtures.

Run: python tests/core/test_map_reference.py (or pytest).
"""
import os
import pathlib
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import map_reference as m  # noqa: E402

FIX = pathlib.Path(__file__).resolve().parents[1] / "fixtures"


def _study():
    d = tempfile.mkdtemp()
    for f in ("aoi.geojson", "pred.gpkg", "ref.gpkg", "study.yaml"):
        shutil.copy(FIX / f, d)
    return d, os.path.join(d, "study.yaml")


def _mr(d, **kw):
    base = dict(predicted=os.path.join(d, "pred.gpkg"),
                reference=os.path.join(d, "ref.gpkg"),
                audit_target="my_map")
    base.update(kw)
    return m.MapReference(**base)


def test_audit_target_required():
    d, p = _study()
    r = m.apply(p, _mr(d, audit_target="  "))
    assert not r.ok and "Give the dataset a name" in r.message


def test_missing_file_plain():
    d, p = _study()
    r = m.apply(p, _mr(d, reference=os.path.join(d, "nope.gpkg")))
    assert not r.ok and "could not be found" in r.message


def test_saves_utf8_and_keeps_other_keys():
    d, p = _study()
    r = m.apply(p, _mr(d, audit_target="Kigali é roofs"))
    assert r.ok, r.message
    raw = open(p, "rb").read()
    text = raw.decode("utf-8")
    assert not raw.startswith((b"\xff\xfe", b"\xfe\xff"))
    assert "Kigali é roofs" in text
    assert "predicted: pred.gpkg" in text and "n_total: 30" in text
    assert not os.path.exists(os.path.join(d, ".fairsample_check.yaml"))


def test_library_refusal_leaves_file_untouched():
    d, p = _study()
    before = open(p, "rb").read()
    with open(os.path.join(d, "bad.gpkg"), "wb") as f:
        f.write(b"x")
    r = m.apply(p, _mr(d, predicted=os.path.join(d, "bad.gpkg")))
    # either the library refuses (file untouched) or reads it lazily
    if not r.ok:
        assert open(p, "rb").read() == before
        assert "cannot use" in r.message


def test_confidence_filter_and_errors():
    d, p = _study()
    calls = []

    def fake(src, dst, col, mn):
        calls.append((col, mn))
        shutil.copy(src, dst)
        return 5, 10
    r = m.apply(p, _mr(d, confidence_field="score", confidence_min=0.5),
                filter_fn=fake)
    assert r.ok and r.filtered == (5, 10) and calls == [("score", 0.5)]
    assert "inputs/pred_conf0.5.gpkg" in open(p, encoding="utf-8").read()
    assert "5 of 10" in r.message

    def nocol(*a):
        raise KeyError("score")
    r = m.apply(p, _mr(d, confidence_field="score", confidence_min=0.5),
                filter_fn=nocol)
    assert not r.ok and "no column called 'score'" in r.message
    r = m.apply(p, _mr(d, confidence_field="score", confidence_min=0.5),
                filter_fn=lambda *a: (0, 10))
    assert not r.ok and "Lower the limit" in r.message


def test_real_filter_missing_column():
    d, p = _study()
    r = m.apply(p, _mr(d, confidence_field="score", confidence_min=0.5))
    assert not r.ok and "no column called" in r.message


def test_read_saved_fills_the_page():
    d = tempfile.mkdtemp()
    sp = os.path.join(d, "study.yaml")
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write("design: {audit_target: SAM3}\n"
                 "audit: {predicted: inputs/map.gpkg, reference: ref.gpkg}\n")
    r = m.read_saved(sp)
    assert r.audit_target == "SAM3"
    assert r.predicted == os.path.normpath(os.path.join(d, "inputs/map.gpkg"))
    assert r.reference == os.path.normpath(os.path.join(d, "ref.gpkg"))
    with open(sp, "w", encoding="utf-8") as fh:
        fh.write("design: {audit_target: SAM3}\n")
    r = m.read_saved(sp)
    assert (r.predicted, r.reference, r.audit_target) == ("", "", "SAM3")
    assert m.read_saved(os.path.join(d, "missing.yaml")) == m.MapReference()


def _no_groups(p):
    import yaml
    with open(p, encoding="utf-8") as fh:
        data = yaml.safe_load(fh)
    data.pop("strata", None)
    with open(p, "w", encoding="utf-8") as fh:
        yaml.safe_dump(data, fh)


def test_saves_before_groups_are_chosen():
    """A Check study made from scratch reaches step 2 before the groups
    (step 3): the map is saved and the page says the groups come next."""
    d, p = _study()
    _no_groups(p)
    r = m.apply(p, _mr(d))
    assert r.ok, r.message
    assert "groups (step 3)" in r.message
    assert "predicted: pred.gpkg" in open(p, encoding="utf-8").read()


def test_refusal_before_groups_names_only_the_real_fault():
    d, p = _study()
    _no_groups(p)
    before = open(p, "rb").read()
    with open(os.path.join(d, "bad.gpkg"), "wb") as f:
        f.write(b"x")
    r = m.apply(p, _mr(d, predicted=os.path.join(d, "bad.gpkg")))
    if not r.ok:
        assert "strata" not in r.message, r.message
        assert open(p, "rb").read() == before


def test_label_here_needs_no_reference_file():
    """Damage and Land cover (and Buildings drawn on step 6): the reference
    is made on step 6, so step 2 saves without a file and drops an old one."""
    d, p = _study()
    _no_groups(p)       # the fixture's groups are counted from the reference
    assert m.check_inputs(_mr(d, reference="", label_here=True)) == ""
    assert "reference" in m.check_inputs(_mr(d, reference=""))
    r = m.apply(p, _mr(d, reference=os.path.join(d, "ref.gpkg"),
                       label_here=True))
    assert r.ok, r.message
    text = open(p, encoding="utf-8").read()
    assert "reference:" not in text and "predicted: pred.gpkg" in text
    saved = m.read_saved(p)
    assert saved.label_here and saved.reference == ""


def test_drawn_outlines_stay_the_reference():
    d, p = _study()
    os.makedirs(os.path.join(d, "inputs"))
    drawn = os.path.join(d, "inputs", "reference_buildings.gpkg")
    shutil.copy(os.path.join(d, "ref.gpkg"), drawn)
    assert m.is_drawn_reference(d, drawn)
    assert m.is_drawn_reference(d, "inputs/reference_buildings.gpkg")
    assert not m.is_drawn_reference(d, os.path.join(d, "ref.gpkg"))
    r = m.apply(p, _mr(d, reference=drawn, label_here=True))
    assert r.ok, r.message
    text = open(p, encoding="utf-8").read()
    assert "reference: inputs/reference_buildings.gpkg" in text
    assert m.read_saved(p).label_here
    # any other file is a reference file
    r = m.apply(p, _mr(d))
    assert r.ok and not m.read_saved(p).label_here


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
    print("ok")
