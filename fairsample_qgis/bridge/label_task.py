# SPDX-License-Identifier: GPL-2.0-or-later
"""Load labels off the UI thread (QgsTask); logic is in ``core.labels``."""
from qgis.core import QgsApplication, QgsTask

from ..core import labels


class LabelTask(QgsTask):
    def __init__(self, labels_path, sample_path, on_done):
        super().__init__("FairSample: loading labels")
        self.args = (labels_path, sample_path)
        self.on_done = on_done  # callable(LabelResult), UI thread
        self.result = None

    def run(self):
        self.result = labels.load(*self.args)  # worker thread: no widgets
        return self.result.ok

    def finished(self, ok):
        self.on_done(self.result or labels.LabelResult(
            message="Loading the labels stopped unexpectedly."))


def start_load(owner, labels_path, sample_path, on_done):
    task = LabelTask(labels_path, sample_path, on_done)
    owner._label_task = task  # keep a reference until it finishes
    QgsApplication.taskManager().addTask(task)
    return task
