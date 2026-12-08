# SPDX-License-Identifier: GPL-2.0-or-later
"""Validate/save map & reference off the UI thread; logic is in core."""
from qgis.core import QgsApplication, QgsTask

from ..core import map_reference
from . import fresh_thread


class MapReferenceTask(QgsTask):
    def __init__(self, study_path, mr, on_done):
        super().__init__("FairSample: checking dataset and reference")
        self.args = (study_path, mr)
        self.on_done = on_done  # callable(ApplyResult), UI thread
        self.result = None

    def run(self):
        self.result = fresh_thread.call(map_reference.apply, *self.args)
        return self.result.ok

    def finished(self, ok):
        self.on_done(self.result or map_reference.ApplyResult(
            message="The check of the inputs stopped unexpectedly."))


def start(owner, study_path, mr, on_done):
    task = MapReferenceTask(study_path, mr, on_done)
    owner._mapref_task = task
    QgsApplication.taskManager().addTask(task)
    return task
