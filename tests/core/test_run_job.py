# SPDX-License-Identifier: GPL-2.0-or-later
"""core/run_job with a fake library (no real run).

Run: python tests/core/test_run_job.py (or pytest).
"""
import os
import pathlib
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import run_job  # noqa: E402

STUDY = pathlib.Path(__file__).resolve().parents[1] / "fixtures" / "study.yaml"


class Cfg:
    output = {"dir": "out", "name": "testburg"}


class Cancelled(Exception):
    pass


class Ev:
    def __init__(self, stage, fraction):
        self.stage, self.fraction = stage, fraction


def _load(path):
    assert str(path) == str(STUDY)
    return Cfg(), ["a note"]


def test_success():
    prog, lines = [], []

    def run(cfg, stage, log, on_event, should_cancel):
        assert stage == "run"
        log("hello")
        on_event(Ev("frame", 0.5))
        on_event(Ev("report", 1.0))
        on_event(Ev("unknown", 1.0))

    r = run_job.execute(STUDY, prog.append, lines.append, load=_load, run=run)
    assert r.ok and r.folder == "out" and r.name == "testburg"
    assert lines == ["NOTE: a note", "hello"]
    assert prog == sorted(prog) and prog[-1] == 1.0


def test_permission_error():
    def run(cfg, **kw):
        raise PermissionError(13, "denied", "x_design.csv")
    r = run_job.execute(STUDY, load=_load, run=run)
    assert not r.ok and "open in" in r.message and "Excel" in r.message


def test_cancel():
    def run(cfg, **kw):
        raise Cancelled("measure")
    r = run_job.execute(STUDY, load=_load, run=run)
    assert r.cancelled and not r.ok and r.message == run_job.CANCELLED_MSG


def test_other_error_and_load_error():
    def run(cfg, **kw):
        raise ValueError("no reference tiles")
    r = run_job.execute(STUDY, load=_load, run=run)
    assert not r.ok and "no reference tiles" in r.message

    def bad(path):
        raise FileNotFoundError(2, "nope", "pred.gpkg")
    r = run_job.execute(STUDY, load=bad, run=run)
    assert "pred.gpkg" in r.message


def test_design_stage():
    seen = []

    def run(cfg, stage, log, on_event, should_cancel):
        seen.append(stage)
        on_event(Ev("export", 1.0))

    r = run_job.execute(STUDY, load=_load, run=run, stage="design")
    assert seen == ["design"] and r.ok and r.message == "Design finished."
    assert r.folder == "out" and r.name == "testburg"


def test_design_errors_say_design():
    def run(cfg, **kw):
        raise PermissionError(13, "denied", "x_design.csv")
    r = run_job.execute(STUDY, load=_load, run=run, stage="design")
    assert "open in" in r.message and "Excel" in r.message

    def run2(cfg, **kw):
        raise ValueError("empty frame")
    r = run_job.execute(STUDY, load=_load, run=run2, stage="design")
    assert r.message.startswith("The design could not be completed")


def test_prepare_runs_first_and_never_blocks():
    order, lines = [], []

    def prep(path):
        order.append("prepare")
        raise OSError("locked")

    def load(path):
        order.append("load")
        return _load(path)

    def run(cfg, **kw):
        order.append("run")
    r = run_job.execute(STUDY, log=lines.append, load=load, run=run,
                        stage="design", prepare=prep)
    assert r.ok and order == ["prepare", "load", "run"]
    assert any("plain names not saved" in x for x in lines)


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
    print("OK")
