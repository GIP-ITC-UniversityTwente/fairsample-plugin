# SPDX-License-Identifier: GPL-2.0-or-later
"""Run the Check (``run(stage="run")``) off the UI thread in a QgsTask.

All logic lives in ``core.run_job``; this is the Qt adapter: progress bar,
Cancel button (QgsTask is cancellable), QgsMessageLog lines, a message-bar
result, and opening the Results page on success.
"""
import os

from qgis.core import Qgis, QgsApplication, QgsTask

from ..core import digitise, groups, results, run_job
from . import design_layers, fresh_thread
from . import log as qlog


class CheckTask(QgsTask):
    STAGE = "run"
    TITLE = "FairSample: checking the map"

    def __init__(self, study_path, on_done=None):
        super().__init__(self.TITLE, QgsTask.Flag.CanCancel)
        self.study_path = study_path
        self.on_done = on_done  # callable(JobResult), runs on the UI thread
        self.result = None

    def run(self):
        # Worker thread: no widgets here.
        self.result = fresh_thread.call(
            run_job.execute, self.study_path,
            progress=lambda f: self.setProgress(f * 100.0),
            log=qlog.info,
            is_canceled=self.isCanceled, stage=self.STAGE,
            prepare=groups.write_display_names)
        return self.result.ok or self.result.cancelled

    def finished(self, ok):
        # UI thread again.
        res = self.result or run_job.JobResult(
            message="The check stopped unexpectedly. See the FairSample log.")
        if self.on_done:
            self.on_done(res)


class DesignTask(CheckTask):
    """Same job, library stage "design" (draw the sample, no measuring)."""
    STAGE = "design"
    TITLE = "FairSample: designing the sample"


def _release(study_path):
    """Let go of the design GeoPackage the run rewrites: QGIS holding it open
    (the sampled places on the map) makes the run fail on Windows. Returns
    a callable that puts the layers back from ``folder``/``name``."""
    gpkg = digitise.design_gpkg(study_path)
    try:
        removed = design_layers.release(gpkg)
    except Exception as exc:  # noqa: BLE001 - the run then says it plainly
        qlog.info(f"NOTE: design layers not released: {exc!r}")
        removed = 0

    def restore(folder=None, name=None):
        if not removed:
            return
        try:
            if folder is None:
                folder = os.path.dirname(gpkg)
                name = os.path.basename(gpkg)[:-len("_design.gpkg")]
            design_layers.show(results.locate(folder, name))
        except Exception as exc:  # noqa: BLE001 - only the map is affected
            qlog.info(f"NOTE: design layers not shown again: {exc!r}")
    return restore


def start_check(dock, study_path):
    """Queue a Check for ``study_path``; show the outcome on ``dock``."""
    restore = _release(study_path)

    def done(res):
        bar = dock.iface.messageBar()
        restore(res.folder, res.name) if res.ok else restore()
        if res.ok:
            bar.pushMessage("FairSample", res.message, Qgis.MessageLevel.Success)
            if res.folder:
                dock.show_results(res.folder, res.name)
        elif res.cancelled:
            bar.pushMessage("FairSample", res.message, Qgis.MessageLevel.Info)
        else:
            qlog.error(res.message)
            bar.pushMessage("FairSample", res.message,
                            Qgis.MessageLevel.Warning, 0)

    task = CheckTask(study_path, done)
    dock._check_task = task  # keep a reference until it finishes
    QgsApplication.taskManager().addTask(task)
    return task


def start_design(dock, study_path):
    """Queue a design run; on success draw it on the canvas (frame by
    stratum, sampled places on top). Read-only: no tile editing (#18)."""
    restore = _release(study_path)

    def done(res):
        bar = dock.iface.messageBar()
        if not (res.ok and res.folder):
            restore()   # on success show_design draws the new layers
        if res.ok:
            bar.pushMessage("FairSample", res.message, Qgis.MessageLevel.Success)
            if res.folder:
                dock.show_design(res.folder, res.name)
        elif res.cancelled:
            bar.pushMessage("FairSample", res.message, Qgis.MessageLevel.Info)
        else:
            qlog.error(res.message)
            bar.pushMessage("FairSample", res.message,
                            Qgis.MessageLevel.Warning, 0)

    task = DesignTask(study_path, done)
    dock._design_task = task
    QgsApplication.taskManager().addTask(task)
    return task
