# SPDX-License-Identifier: GPL-2.0-or-later
"""Run a task's work in a new Python thread (called from ``QgsTask.run``).

Why: QGIS runs tasks on reused pool threads. pyproj (3.7, shipped with QGIS)
keeps each thread's PROJ context in a raw thread-local pointer *and* in a
Python ``threading.local``. When a task returns, Python drops the thread
state, the context is destroyed, but the raw pointer stays; the next task
on the same pool thread that makes a CRS uses freed memory and QGIS
crashes (access violation / heap corruption). A new thread per task always
starts with a fresh context and takes it with it when it ends.
"""
import threading


def call(fn, *args, **kwargs):
    """``fn(*args, **kwargs)`` in a new thread; its result, or its
    exception raised again here."""
    box = {}

    def target():
        try:
            box["result"] = fn(*args, **kwargs)
        except BaseException as exc:  # noqa: BLE001 - re-raised below
            box["error"] = exc

    th = threading.Thread(target=target, name="fairsample-task", daemon=True)
    th.start()
    th.join()
    if "error" in box:
        raise box["error"]
    return box.get("result")
