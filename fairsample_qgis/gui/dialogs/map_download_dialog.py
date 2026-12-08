# SPDX-License-Identifier: GPL-2.0-or-later
"""Check mode step 2: "I don't have this map: download it for my area".

Pick the product, see the size, release, licence and warnings first (plan),
then download in a QgsTask with progress and Cancel. On success the caller
fills in the map file and uses the product id as the report name
(``design.audit_target``, so the circularity check runs). Logic is in
``core.map_download``.
"""
from qgis.PyQt.QtWidgets import (QComboBox, QDialog, QFormLayout,
                                 QHBoxLayout, QLabel, QProgressBar,
                                 QPushButton, QVBoxLayout)

from ...bridge import map_download_task
from ..i18n import tr


class MapDownloadDialog(QDialog):
    def __init__(self, study_path, products, parent=None):
        super().__init__(parent)
        self.study_path = study_path
        self.result = None          # FetchResult on success
        self._plan = None
        self._fetch = None          # running FetchTask
        self._closed = False
        self.setWindowTitle(tr("FairSample: download the dataset"))
        self.resize(520, 360)
        lay = QVBoxLayout(self)
        intro = QLabel(tr("FairSample downloads only the tiles over your "
                          "area and keeps the buildings in it. Check the "
                          "size before you start."))
        intro.setWordWrap(True)
        lay.addWidget(intro)
        form = QFormLayout()
        self.product = QComboBox()
        for pid, title in products:
            self.product.addItem(title, pid)
        self.product.currentIndexChanged.connect(self._replan)
        form.addRow(tr("Dataset"), self.product)
        self.info = QLabel("")
        self.info.setWordWrap(True)
        form.addRow(self.info)
        lay.addLayout(form)
        self.warn = QLabel("")
        self.warn.setWordWrap(True)
        lay.addWidget(self.warn)
        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setVisible(False)
        lay.addWidget(self.bar)
        self.status = QLabel("")
        self.status.setWordWrap(True)
        lay.addWidget(self.status)
        lay.addStretch(1)
        row = QHBoxLayout()
        row.addStretch(1)
        self.go = QPushButton(tr("Download"))
        self.go.setEnabled(False)
        self.go.clicked.connect(self._download)
        self.cancel = QPushButton(tr("Cancel"))
        self.cancel.clicked.connect(self.reject)
        row.addWidget(self.go)
        row.addWidget(self.cancel)
        lay.addLayout(row)
        self._replan()

    def _pid(self):
        return self.product.currentData()

    # -- plan: size and warnings first -----------------------------------
    def _replan(self, *_):
        self._plan = None
        self.go.setEnabled(False)
        self.info.setText(tr("Checking the size of the download..."))
        self.warn.setText("")
        self.status.setText("")
        self.product.setEnabled(False)
        map_download_task.start_plan(self, self.study_path, self._pid(),
                                     self._planned)

    def _planned(self, res):
        if self._closed:
            return
        self.product.setEnabled(True)
        if res.product != self._pid():
            return                       # the choice changed meanwhile
        if not res.ok:
            self.info.setText(_red(tr(res.message)))
            return
        self._plan = res
        self.info.setText(
            tr("Release: {release}<br>Size: {size} in {n} tile(s)<br>"
               "Licence: {licence}<br>Credit: {attr}").format(
                release=_esc(res.release), size=_esc(res.size), n=res.n_tiles,
                licence=_esc(res.licence), attr=_esc(res.attribution)))
        self.warn.setText("<br>".join(
            tr("Warning: {w}").format(w=_esc(w)) for w in res.warnings))
        self.go.setEnabled(True)

    # -- download --------------------------------------------------------
    def _download(self):
        if not self._plan:
            return
        self.go.setEnabled(False)
        self.product.setEnabled(False)
        self.bar.setValue(0)
        self.bar.setVisible(True)
        self.status.setText(tr("Downloading..."))
        self._fetch = map_download_task.start_fetch(
            self, self.study_path, self._plan.product, self._plan.plan,
            self._fetched, on_progress=lambda p: self.bar.setValue(int(p)))

    def _fetched(self, res):
        self._fetch = None
        if self._closed:
            return
        self.bar.setVisible(False)
        self.product.setEnabled(True)
        if res.ok:
            self.result = res
            self.accept()
            return
        self.go.setEnabled(self._plan is not None)
        self.status.setText(tr(res.message) if res.cancelled
                            else _red(tr(res.message)))

    def reject(self):
        """Cancel stops a running download (nothing is saved); otherwise
        it closes the dialog."""
        if self._fetch is not None:
            self.status.setText(tr("Cancelling..."))
            self._fetch.cancel()
            return
        self._closed = True
        super().reject()


def _esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;")
            .replace(">", "&gt;"))


def _red(t):
    return f"<span style='color:#c62828'>{_esc(t)}</span>"
