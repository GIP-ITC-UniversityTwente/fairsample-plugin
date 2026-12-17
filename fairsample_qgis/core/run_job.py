# SPDX-License-Identifier: GPL-2.0-or-later
"""The Check run as plain Python: load a study file, call the library's
``run(stage="run")``, turn the outcome into something to show. No Qt.

``bridge/run_task.py`` runs :func:`execute` inside a QgsTask. The library
does all the work and all the numbers; this module only routes progress and
cancellation and words the failures plainly.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field

from . import library

CANCELLED_MSG = "Cancelled. Nothing was saved."
PERMISSION_MSG = (
    "FairSample could not write a results file because it is open in "
    "another program (often Excel) or the folder is read-only. Close the "
    "file and run it again.")
STAGES = ("validate", "frame", "read_inputs", "strata", "allocate",
          "select", "export", "measure", "report")


@dataclass
class JobResult:
    ok: bool = False
    cancelled: bool = False
    message: str = ""
    folder: str | None = None
    name: str | None = None
    notes: list = field(default_factory=list)


def fraction(stage_index: int, n_stages: int, within: float) -> float:
    """Overall progress 0..1 from the stage position and progress in it."""
    if n_stages <= 0:
        return 0.0
    return min(max((stage_index + min(max(within, 0.0), 1.0)) / n_stages,
                   0.0), 1.0)


def plain_error(exc: BaseException, what: str = "check") -> str:
    """One plain sentence (or two) for a failure; the detail goes to the log."""
    if isinstance(exc, PermissionError):
        return PERMISSION_MSG
    if isinstance(exc, FileNotFoundError):
        what = exc.filename or str(exc)
        return f"FairSample could not find a file the study needs: {what}"
    if type(exc).__name__ == "Cancelled":
        return CANCELLED_MSG
    text = str(exc).strip() or type(exc).__name__
    return f"The {what} could not be completed: {text}"


def execute(path, progress=None, log=None, is_canceled=None,
            load=None, run=None, stage="run", precheck=None,
            prepare=None) -> JobResult:
    """Run the study at ``path``. ``progress(0..1)`` and ``log(line)`` are
    optional; ``is_canceled()`` is polled by the library between steps.
    ``load``/``run`` default to core.library (replaceable in tests).
    ``stage`` is the library stage: "run" (check) or "design" (plan).
    ``precheck(path)`` returns a plain reason to refuse before the check
    (default: every place of a drawn Buildings reference, or every point of the
    Land cover grid, must be finished).
    ``prepare(path)`` brings the study up to date just before loading (the
    run task passes ``groups.write_display_names``); a failure is only
    logged."""
    what = "design" if stage == "design" else "check"
    load = load or library.load_and_validate
    run = run or library.run
    log = log or (lambda line: None)
    progress = progress or (lambda f: None)

    def on_event(ev):
        if ev.stage in STAGES:
            progress(fraction(STAGES.index(ev.stage), len(STAGES),
                              ev.fraction))

    if stage != "design":
        if precheck is None:
            from . import digitise, field_labels, point_grid, sample_summary

            def precheck(study):
                return (sample_summary.draw_guard(study)
                        or digitise.check_ready(study)
                        or point_grid.check_ready(study)
                        or field_labels.check_ready(study)
                        # Damage: the labels file is written from the
                        # progress now, so it is never older than it
                        or field_labels.write_for_check(study)
                        # Land cover: the same, from the points
                        or point_grid.write_for_check(study)
                        # Buildings drawn here: the status of every place,
                        # so "Can't tell" places are left out
                        or digitise.write_for_check(study))
        try:
            why = precheck(path)
        except Exception as exc:  # noqa: BLE001 - never block on a bug here
            log(f"NOTE: completeness check skipped: {exc!r}")
            why = ""
        if why:
            return JobResult(message=why)
    if prepare is not None:
        try:
            res = prepare(path)
            if res is not None and not getattr(res, "ok", True):
                log(f"NOTE: plain names not saved: {res.message}")
        except Exception as exc:  # noqa: BLE001 - never block on a bug here
            log(f"NOTE: plain names not saved: {exc!r}")
    try:
        cfg, notes = load(path)
    except Exception as exc:  # noqa: BLE001 - shown plainly, detail logged
        log(f"ERROR loading {path}: {exc!r}")
        return JobResult(message=plain_error(exc, what))
    for n in notes:
        log(f"NOTE: {n}")
    try:
        run(cfg, stage=stage, log=log, on_event=on_event,
            should_cancel=is_canceled)
    except Exception as exc:  # noqa: BLE001
        log(f"ERROR: {exc!r}")
        if type(exc).__name__ == "Cancelled":
            return JobResult(cancelled=True, message=CANCELLED_MSG,
                             notes=list(notes))
        return JobResult(message=plain_error(exc, what), notes=list(notes))
    out = cfg.output or {}
    folder = out.get("dir")
    if folder and out.get("name"):
        from . import sample_summary as _ss
        _ss.save_draw_settings(path, os.fspath(folder), out.get("name"))
    return JobResult(ok=True, message=("Design finished." if what == "design"
                                       else "Check finished."),
                     folder=os.fspath(folder) if folder else None,
                     name=out.get("name"), notes=list(notes))
