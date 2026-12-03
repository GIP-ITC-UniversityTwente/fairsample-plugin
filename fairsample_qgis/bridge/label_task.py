# SPDX-License-Identifier: GPL-2.0-or-later
"""Load labels off the UI thread (QgsTask); logic is in ``core.labels``."""
from qgis.core import QgsApplication, QgsTask

from ..core import labels
from . import fresh_thread


class LabelTask(QgsTask):
    def __init__(self, labels_path, sample_path, on_done, label_cols=None):
        super().__init__("FairSample: loading labels")
        self.args = (labels_path, sample_path)
        self.label_cols = label_cols
        self.on_done = on_done  # callable(LabelResult), UI thread
        self.result = None

    def run(self):
        # worker thread: no widgets
        self.result = fresh_thread.call(labels.load, *self.args,
                                        label_cols=self.label_cols)
        return self.result.ok

    def finished(self, ok):
        self.on_done(self.result or labels.LabelResult(
            message="Loading the labels stopped unexpectedly."))


def start_load(owner, labels_path, sample_path, on_done, label_cols=None):
    task = LabelTask(labels_path, sample_path, on_done, label_cols)
    owner._label_task = task  # keep a reference until it finishes
    QgsApplication.taskManager().addTask(task)
    return task
