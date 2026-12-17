# SPDX-License-Identifier: GPL-2.0-or-later
"""Locate and read a finished run from disk. No Qt, stdlib only.

Everything shown after a run comes from these files, never from memory:
``<name>_design.gpkg|.json|.csv`` and ``<name>_report.json|.html``.
The CRS is taken from the GeoPackage itself; a CSV is never
given a guessed CRS. Numbers are passed through as the library wrote them;
nothing is recomputed.
"""
from __future__ import annotations

import csv
import dataclasses
import json
import pathlib
import sqlite3

GPKG_LAYERS = ("frame_tiles", "sample_tiles")
#: Written only for a design with reserve places (library PR-10).
RESERVE_LAYER = "reserve_tiles"
_SUFFIXES = ("design.json", "design.gpkg", "design.csv",
             "report.json", "report.html")


class ResultsError(Exception):
    """A results folder is missing a file or holds an unreadable one."""


@dataclasses.dataclass
class LayerInfo:
    name: str
    crs_wkt: str | None
    crs_auth: str | None  # e.g. "EPSG:4326"; None for a local CRS
    feature_count: int


@dataclasses.dataclass
class Results:
    name: str
    folder: pathlib.Path
    design_json: pathlib.Path | None = None
    design_gpkg: pathlib.Path | None = None
    design_csv: pathlib.Path | None = None
    report_json: pathlib.Path | None = None
    report_html: pathlib.Path | None = None

    @property
    def has_report(self) -> bool:
        return self.report_json is not None


def _paths(folder: pathlib.Path, name: str) -> dict:
    out = {}
    for suffix in _SUFFIXES:
        p = folder / f"{name}_{suffix}"
        out[suffix.replace(".", "_")] = p if p.is_file() else None
    return out


def names_in(folder) -> list[str]:
    """Run names in a folder (those with a design or report file)."""
    folder = pathlib.Path(folder)
    found = set()
    for suffix in ("_design.json", "_design.gpkg", "_report.json"):
        for p in folder.glob(f"*{suffix}"):
            found.add(p.name[: -len(suffix)])
    return sorted(found)


def locate(folder, name: str | None = None) -> Results:
    """Find the files of one run.

    With no name, the folder must hold exactly one run.
    """
    folder = pathlib.Path(folder)
    if not folder.is_dir():
        raise ResultsError(f"Folder not found: {folder}")
    if name is None:
        names = names_in(folder)
        if not names:
            raise ResultsError(f"No FairSample results in {folder}")
        if len(names) > 1:
            raise ResultsError(f"{folder} holds several runs "
                               f"({', '.join(names)}); pick one")
        name = names[0]
    paths = _paths(folder, name)
    if not any(paths.values()):
        raise ResultsError(f"No results named '{name}' in {folder}")
    return Results(name=name, folder=folder, **paths)


def _json(path: pathlib.Path | None, what: str) -> dict:
    if path is None:
        raise ResultsError(f"The {what} file is missing")
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except (OSError, ValueError) as exc:
        raise ResultsError(f"Cannot read {path.name}: {exc}") from exc


def read_design(res: Results) -> dict:
    """The ``_design.json`` sidecar: context (incl. ``crs``), strata, pi."""
    return _json(res.design_json, "design sidecar (_design.json)")


def read_report(res: Results) -> dict:
    """The ``_report.json``: headline metrics, per-group verdicts, notes."""
    return _json(res.report_json, "report (_report.json)")


def read_design_csv(res: Results) -> list[dict]:
    """Design rows as dicts.

    ``x``/``y`` are in the design's local CRS (sidecar ``context.crs``).
    """
    if res.design_csv is None:
        raise ResultsError("The design CSV is missing")
    try:
        with open(res.design_csv, newline="", encoding="utf-8-sig") as fh:
            rows = list(csv.DictReader(fh))
    except OSError as exc:
        raise ResultsError(
            f"Cannot read {res.design_csv.name}: {exc}") from exc
    for row in rows:
        if row.get("unit_id") not in (None, ""):
            row["unit_id"] = int(float(row["unit_id"]))
        for key in ("x", "y", "area", "pi", "weight"):
            if row.get(key) not in (None, ""):
                row[key] = float(row[key])
    return rows


_LAYER_SQL = (
    "SELECT c.table_name, s.definition, s.organization, "
    "s.organization_coordsys_id "
    "FROM gpkg_contents c "
    "LEFT JOIN gpkg_spatial_ref_sys s ON s.srs_id = c.srs_id "
    "WHERE c.data_type = 'features'")


def _layer_info(con, table, wkt, org, code) -> LayerInfo:
    n = con.execute(f'SELECT COUNT(*) FROM "{table}"').fetchone()[0]
    auth = None
    if org and org.upper() != "NONE" and code and code > 0:
        auth = f"{org}:{code}"
    if not wkt or wkt == "undefined":
        wkt = None
    return LayerInfo(table, wkt, auth, n)


def gpkg_layers(res: Results) -> dict[str, LayerInfo]:
    """CRS stored in the file and feature count, per design layer."""
    gpkg = res.design_gpkg
    if gpkg is None:
        raise ResultsError("The design GeoPackage is missing")
    try:
        con = sqlite3.connect(f"file:{gpkg.as_posix()}?mode=ro", uri=True)
    except sqlite3.Error as exc:
        raise ResultsError(f"Cannot open {gpkg.name}: {exc}") from exc
    try:
        out = {row[0]: _layer_info(con, *row)
               for row in con.execute(_LAYER_SQL).fetchall()
               if row[0] in GPKG_LAYERS + (RESERVE_LAYER,)}
    except sqlite3.Error as exc:
        raise ResultsError(
            f"{gpkg.name} is not a valid design GeoPackage: {exc}") from exc
    finally:
        con.close()
    missing = [n for n in GPKG_LAYERS if n not in out]
    if missing:
        raise ResultsError(
            f"{gpkg.name} lacks layer(s): {', '.join(missing)}")
    return out


def design_crs(res: Results) -> str:
    """The design's local equal-area CRS (PROJ string) from the sidecar."""
    crs = read_design(res).get("context", {}).get("crs")
    if not crs:
        raise ResultsError(
            "The design sidecar has no CRS; refusing to guess one")
    return crs
