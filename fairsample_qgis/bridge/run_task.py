# SPDX-License-Identifier: GPL-2.0-or-later
"""Run the Check (``run(stage="run")``) off the UI thread in a QgsTask.

All logic lives in ``core.run_job``; this is the Qt adapter: progress bar,
Cancel button (QgsTask is cancellable), QgsMessageLog lines, a message-bar
result, and opening the Results page on success.
"""
from qgis.core import Qgis, QgsApplication, QgsTask

from ..core import run_job
from . import log as qlog


class CheckTask(QgsTask):
    def __init__(self, study_path, on_done=None):
        super().__init__("FairSample: checking the map", QgsTask.Flag.CanCancel)
        self.study_path = study_path
        self.on_done = on_done  # callable(JobResult), runs on the UI thread
        self.result = None

    def run(self):
        # Worker thread: no widgets here.
        self.result = run_job.execute(
            self.study_path,
            progress=lambda f: self.setProgress(f * 100.0),
            log=qlog.info,
            is_canceled=self.isCanceled)
        return self.result.ok or self.result.cancelled

    def finished(self, ok):
        # UI thread again.
        res = self.result or run_job.JobResult(
            message="The check stopped unexpectedly. See the FairSample log.")
        if self.on_done:
            self.on_done(res)


def start_check(dock, study_path):
    """Queue a Check for ``study_path``; show the outcome on ``dock``."""
    def done(res):
        bar = dock.iface.messageBar()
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
