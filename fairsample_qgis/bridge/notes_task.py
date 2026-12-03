# SPDX-License-Identifier: GPL-2.0-or-later
"""Validate / Budget off the UI thread (the library import can be slow).

Logic lives in ``core.checks``; this only runs it in a QgsTask and hands the
outcome to the dock's message area.
"""
from qgis.core import QgsApplication, QgsTask

from ..core import budget_fields, checks
from . import fresh_thread
from . import log as qlog


class NotesTask(QgsTask):
    def __init__(self, title, func, study_path, on_done):
        super().__init__(title, QgsTask.Flag.CanCancel)
        self.func, self.study_path, self.on_done = func, study_path, on_done
        self.outcome = None

    def run(self):
        # worker thread: no widgets
        self.outcome = fresh_thread.call(self.func, self.study_path)
        return True

    def finished(self, ok):
        out = self.outcome or checks.CheckOutcome(
            False, "That stopped unexpectedly. See the FairSample log.")
        qlog.info(out.text)
        self.on_done(out)


def start(dock, kind, study_path, on_done):
    func, title = {
        "validate": (checks.validate, "FairSample: validating the settings"),
        "estimate": (budget_fields.estimate,
                     "FairSample: working out the expected numbers"),
        "budget": (checks.budget, "FairSample: working out the budget"),
    }[kind]
    task = NotesTask(title, func, study_path, on_done)
    dock._notes_task = task
    QgsApplication.taskManager().addTask(task)
    return task
