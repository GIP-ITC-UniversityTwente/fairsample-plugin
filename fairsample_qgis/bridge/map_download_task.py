# SPDX-License-Identifier: GPL-2.0-or-later
"""Plan and download the map being checked off the UI thread (QgsTask,
with progress and Cancel). Logic is in ``core.map_download``."""
from qgis.core import QgsApplication, QgsTask

from ..core import map_download
from . import fresh_thread
from . import log as qlog


class PlanTask(QgsTask):
    def __init__(self, study_path, product, on_done):
        super().__init__("FairSample: checking the dataset download")
        self.args = (study_path, product)
        self.on_done = on_done  # callable(PlanResult), UI thread
        self.result = None

    def run(self):
        self.result = fresh_thread.call(map_download.plan, *self.args,
                                        log=qlog.info)
        return self.result.ok

    def finished(self, ok):
        self.on_done(self.result or map_download.PlanResult(
            message="Checking the download stopped unexpectedly."))


class FetchTask(QgsTask):
    def __init__(self, study_path, product, plan, on_done, on_progress=None):
        super().__init__("FairSample: downloading the dataset",
                         QgsTask.Flag.CanCancel)
        self.args = (study_path, product, plan)
        self.on_done = on_done  # callable(FetchResult), UI thread
        if on_progress:
            self.progressChanged.connect(on_progress)
        self.result = None

    def run(self):
        self.result = fresh_thread.call(
            map_download.fetch, *self.args,
            progress=lambda f: self.setProgress(f * 100.0),
            is_canceled=self.isCanceled, log=qlog.info)
        return self.result.ok or self.result.cancelled

    def finished(self, ok):
        self.on_done(self.result or map_download.FetchResult(
            message="The download stopped unexpectedly. See the FairSample "
                    "log."))


def start_plan(owner, study_path, product, on_done):
    task = PlanTask(study_path, product, on_done)
    owner._plan_task = task  # keep a reference until it finishes
    QgsApplication.taskManager().addTask(task)
    return task


def start_fetch(owner, study_path, product, plan, on_done, on_progress=None):
    task = FetchTask(study_path, product, plan, on_done, on_progress)
    owner._fetch_task = task
    QgsApplication.taskManager().addTask(task)
    return task
