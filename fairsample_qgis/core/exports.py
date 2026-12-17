# SPDX-License-Identifier: GPL-2.0-or-later
"""Copies of a run's output files for "Save as...". No Qt.

Nothing is recomputed: each export is a byte copy of a file the library wrote.
PDF is not offered yet (QGIS print layout).
"""
from __future__ import annotations

import dataclasses
import pathlib
import shutil

from .results import Results


class ExportError(Exception):
    """A problem to show the user in plain words."""


@dataclasses.dataclass
class Export:
    key: str
    label: str
    source: pathlib.Path
    filter: str  # file-dialog filter

    @property
    def default_name(self) -> str:
        return self.source.name


_KINDS = (
    ("groups_csv", "Results per group (CSV)", "report_groups.csv", "CSV (*.csv)"),
    ("tiles_geojson", "Results per place (GeoJSON)", "report_tiles.geojson",
     "GeoJSON (*.geojson)"),
    ("gaps_csv", "Places still to label (CSV)", "report_gaps.csv",
     "CSV (*.csv)"),
    ("design_csv", "Sample design (CSV)", "design.csv", "CSV (*.csv)"),
    ("design_geojson", "Sample design (GeoJSON)", "design.geojson",
     "GeoJSON (*.geojson)"),
)


def available(res: Results) -> list[Export]:
    """Exports whose library file exists in the run's folder."""
    out = []
    for key, label, suffix, flt in _KINDS:
        p = res.folder / f"{res.name}_{suffix}"
        if p.is_file():
            out.append(Export(key, label, p, flt))
    return out


def save_copy(export: Export, dest) -> pathlib.Path:
    """Copy the file to ``dest``; raise ExportError with a plain message."""
    dest = pathlib.Path(dest)
    try:
        shutil.copyfile(export.source, dest)
    except PermissionError:
        raise ExportError(
            f"Could not save {dest.name}. It may be open in Excel or another "
            "program. Close it and try again, or choose another name.")
    except OSError as exc:
        raise ExportError(f"Could not save {dest.name}: {exc.strerror or exc}")
    return dest
