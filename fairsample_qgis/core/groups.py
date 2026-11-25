# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 3 Groups: which communities to compare. No Qt.

The layer catalogue is DATA (``catalogue()``, a list of entries). Which layers
exist is read from the library: ``fairsample.strata.fetch.GHSL_PRODUCTS`` (the
ones the library downloads itself) and ``fairsample.strata.layers.CATALOGUE``
(class tables, axis column, source, resolution, caveat). The plugin adds only
plain-language titles and a default class table. LandScan, Meta RWI and extra
socio-economic layers wait on 510 and are not offered.

A ticked card writes ``strata.layers.<id>`` with the ``ghsl`` backend; "Results
only" writes ``role: report`` and adds the layer's axis column to
``output.report_axes`` (the library groups on columns, not layer ids). Saved
through ``new_study._write_validated`` (UTF-8, library-validated first).
Groups are never combined into one score (#12); reporting stays per group.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import yaml

from . import map_reference, new_study, study_file

DESIGN = "design"
REPORT = "report"
ROLE_TEXT = {DESIGN: "Sampling and results", REPORT: "Results only"}
NEEDS_ONE = ("The sample needs at least one way to split the area. Keep at "
             "least one group set to 'Sampling and results'.")
BACKEND = "ghsl"

# Plain-language text and plugin defaults per library layer id. Only text lives
# here; ids, tables and sources come from the library.
_TEXT = {
    "ghs_smod": ("Settlement type", "city, town or rural", "l1"),
    "ghs_built_c": ("Building type",
                    "residential low / high-rise, non-residential", None),
}


@dataclass
class Entry:
    id: str
    title: str
    hint: str
    backend: str = BACKEND
    needs_file: bool = False
    downloads_itself: bool = True
    default_role: str = DESIGN
    default_ticked: bool = True
    class_tables: list = field(default_factory=list)
    default_class_table: str | None = None
    categories: list = field(default_factory=list)   # labels, default table
    axis: str = ""
    source: str = ""
    version: str = ""
    resolution_m: float = 0.0
    caveat: str = ""

    def info(self) -> str:
        """The (i) tip: source, resolution, year, known limits (UR-16)."""
        res = f"{self.resolution_m:g} m" if self.resolution_m else ""
        text = ", ".join(b for b in (self.source, self.version, res) if b)
        return f"{text}. {self.caveat}" if self.caveat else text


def _library():
    from fairsample.strata.fetch import GHSL_PRODUCTS
    from fairsample.strata.layers import CATALOGUE
    return GHSL_PRODUCTS, CATALOGUE


def catalogue() -> list:
    """One ``Entry`` per layer the library fetches itself."""
    products, lib = _library()
    out = []
    for lid in sorted(products):
        spec = lib.get(lid)
        title, hint, default_table = _TEXT.get(
            lid, (lid.replace("_", " ").capitalize(), "", None))
        tables = list(getattr(spec, "class_tables", {}) or {})
        classes = dict(getattr(spec, "classes", None) or {})
        if default_table in tables:
            classes = dict(spec.class_tables[default_table])
        cats = []
        for v in classes.values():
            if v not in cats:
                cats.append(v)
        out.append(Entry(
            id=lid, title=title, hint=hint, class_tables=tables,
            default_class_table=default_table if default_table in tables
            else None, categories=cats,
            axis=getattr(spec, "axis", ""), source=getattr(spec, "source", ""),
            version=getattr(spec, "version", ""),
            resolution_m=float(getattr(spec, "native_res_m", 0) or 0),
            caveat=getattr(spec, "note", "")))
    return out


def entry(layer_id):
    for e in catalogue():
        if e.id == layer_id:
            return e
    return None


@dataclass
class Choice:
    layer_id: str
    role: str = DESIGN
    class_table: str | None = None


def default_choices() -> dict:
    return {e.id: Choice(e.id, e.default_role, e.default_class_table)
            for e in catalogue() if e.default_ticked}


def _load(study_path):
    text, bad = study_file.read_text(study_path)
    if bad:
        return None, bad
    try:
        return yaml.safe_load(text) or {}, None
    except yaml.YAMLError as exc:
        return None, ("The study settings could not be read: "
                      f"{map_reference.plain_problems(exc)}")


def read_choices(study_path) -> dict:
    """Catalogue layers currently in the study file, as ``Choice`` objects."""
    data, bad = _load(study_path)
    if bad:
        return {}
    layers = (data.get("strata") or {}).get("layers") or {}
    ids = {e.id for e in catalogue()}
    return {n: Choice(n, sp.get("role", DESIGN), sp.get("class_table"))
            for n, sp in layers.items()
            if n in ids and isinstance(sp, dict)}


def check_choices(choices: dict, other_design: int = 0) -> str:
    """Plain-language problem or ''. ``other_design`` counts design layers
    already in the file that the cards do not control."""
    known = {e.id: e for e in catalogue()}
    for c in choices.values():
        e = known.get(c.layer_id)
        if e is None:
            return f"'{c.layer_id}' is not a layer FairSample can fetch."
        if c.role not in ROLE_TEXT:
            return "Choose 'Sampling and results' or 'Results only'."
        if c.class_table and c.class_table not in e.class_tables:
            return (f"{e.title}: the detail level '{c.class_table}' is not "
                    f"available. Choose one of {', '.join(e.class_tables)}.")
    if other_design + sum(c.role == DESIGN for c in choices.values()) < 1:
        return NEEDS_ONE
    return ""


def apply_choices(study_path, choices: dict) -> new_study.Result:
    """Write/remove the catalogue layers in ``strata.layers`` and keep
    ``output.report_axes`` in step; validate, then save."""
    study_path = str(study_path)
    data, bad = _load(study_path)
    if bad:
        return new_study.Result(message=bad)
    strata = dict(data.get("strata") or {})
    layers = dict(strata.get("layers") or {})
    cat = {e.id: e for e in catalogue()}
    other_design = sum(
        1 for n, sp in layers.items() if n not in cat
        and isinstance(sp, dict) and sp.get("role", DESIGN) == DESIGN)
    problem = check_choices(choices, other_design)
    if problem:
        return new_study.Result(message=problem)

    output = dict(data.get("output") or {})
    axes = list(output.get("report_axes") or [])
    for lid, e in cat.items():
        c = choices.get(lid)
        if c is None:
            layers.pop(lid, None)
            if e.axis in axes:
                axes.remove(e.axis)
            continue
        sp = dict(layers.get(lid) or {})
        sp["backend"] = e.backend
        if c.class_table:
            sp["class_table"] = c.class_table
        else:
            sp.pop("class_table", None)
        if c.role == REPORT:
            sp["role"] = REPORT
            if "stratum" not in axes:
                axes.insert(0, "stratum")
            if e.axis and e.axis not in axes:
                axes.append(e.axis)
        else:
            sp.pop("role", None)
            if e.axis in axes:
                axes.remove(e.axis)
        layers[lid] = sp
    if axes == ["stratum"]:
        axes = []
    if axes:
        output["report_axes"] = axes
    else:
        output.pop("report_axes", None)
    if layers:
        strata["layers"] = layers
    else:
        strata.pop("layers", None)
    data["strata"] = strata
    if output:
        data["output"] = output
    res = new_study._write_validated(study_path, data)
    if res.ok:
        res.message = "Groups saved."
    return res
