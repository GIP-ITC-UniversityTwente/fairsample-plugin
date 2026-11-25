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

Own layer as a group (ADR-17, amended): the library now reads a polygon layer
itself (``backend: vector``, PR-7, in the pinned commit), so the plugin does
NOT rasterise. It brings the file into ``inputs/`` and writes
``strata.layers.<name> {backend: vector, path, layer?, field, bins?, role?}``;
the library assigns tiles to polygons and bins numbers. A text field keeps its
values as the groups, a number field is binned (2 to 4 groups). The original
QGIS layer name and field are kept in ``inputs/own_layers.json``.
"""
from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass, field

import yaml

from . import map_reference, new_study, study_file

DESIGN = "design"
REPORT = "report"
ROLE_TEXT = {DESIGN: "Sampling and results", REPORT: "Results only"}
NEEDS_ONE = ("The sample needs at least one way to split the area. Keep at "
             "least one group set to 'Sampling and results'.")
BACKEND = "ghsl"
OWN_BACKEND = "vector"
OWN_SIDECAR = "own_layers.json"   # inputs/: original layer + field per group
OWN_BINS = (2, 3, 4)
_UNSET = object()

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


@dataclass
class OwnLayer:
    """A user polygon layer used as a group (library ``backend: vector``)."""
    name: str                      # id under strata.layers
    path: str                      # the polygon file (any place; copied in)
    field: str
    layer: str | None = None       # layer inside a multi-layer file
    role: str = DESIGN
    bins: int | None = None        # number field only: 2 to 4 groups
    labels: list = field(default_factory=list)
    source_name: str = ""          # the QGIS layer name, for display

    @property
    def axis(self) -> str:
        return f"{self.name}_class"


def own_name(layer_name: str) -> str:
    """A safe, stable group id from a layer name; never a catalogue id."""
    n = re.sub(r"[^0-9a-z_]+", "_", str(layer_name).lower()).strip("_")
    n = n or "layer"
    if n in {e.id for e in catalogue()}:
        n = "own_" + n
    return n


def check_own(o: OwnLayer) -> str:
    """Plain-language problem with an own layer, or ''."""
    if not o.path or not os.path.exists(o.path):
        return "The polygon layer's file could not be found."
    if not o.field:
        return "Choose the field that says which group each polygon is in."
    if o.role not in ROLE_TEXT:
        return "Choose 'Sampling and results' or 'Results only'."
    if o.bins is not None:
        if o.bins not in OWN_BINS:
            return "Split a number into 2, 3 or 4 groups."
        if o.labels and len(o.labels) != o.bins:
            return f"Give {o.bins} group names, one per group."
    return ""


def _is_vector(sp) -> bool:
    return isinstance(sp, dict) and sp.get("backend") == OWN_BACKEND


def read_own(study_path):
    """The own layer saved in the study (absolute path) or None, with its
    original layer name from ``inputs/own_layers.json``."""
    data, bad = _load(study_path)
    if bad:
        return None
    study_dir = os.path.dirname(os.path.abspath(os.fspath(study_path)))
    for n, sp in ((data.get("strata") or {}).get("layers") or {}).items():
        if not _is_vector(sp):
            continue
        meta = {}
        try:
            with open(os.path.join(study_dir, "inputs", OWN_SIDECAR),
                      encoding="utf-8") as fh:
                meta = (json.load(fh) or {}).get(n) or {}
        except (OSError, ValueError, AttributeError):
            pass
        bins = sp.get("bins")
        return OwnLayer(
            name=n, path=os.path.normpath(
                os.path.join(study_dir, sp.get("path", ""))),
            field=sp.get("field", ""), layer=sp.get("layer"),
            role=sp.get("role", DESIGN),
            bins=bins if isinstance(bins, int) else None,
            labels=list(sp.get("labels") or []),
            source_name=meta.get("layer_name", ""))
    return None


def _write_sidecar(study_dir, o):
    inputs = os.path.join(study_dir, "inputs")
    dst = os.path.join(inputs, OWN_SIDECAR)
    if o is None:
        if os.path.exists(dst):
            os.remove(dst)
        return
    os.makedirs(inputs, exist_ok=True)
    with open(dst, "w", encoding="utf-8") as fh:
        json.dump({o.name: {"layer_name": o.source_name or o.name,
                            "field": o.field}}, fh, indent=2)


def apply_choices(study_path, choices: dict, own=_UNSET) -> new_study.Result:
    """Write/remove the catalogue layers in ``strata.layers`` and keep
    ``output.report_axes`` in step; validate, then save.

    ``own``: left alone when omitted; None removes the own layer; an
    ``OwnLayer`` replaces it (its file is copied into ``inputs/``)."""
    study_path = str(study_path)
    data, bad = _load(study_path)
    if bad:
        return new_study.Result(message=bad)
    strata = dict(data.get("strata") or {})
    layers = dict(strata.get("layers") or {})
    cat = {e.id: e for e in catalogue()}
    study_dir = os.path.dirname(os.path.abspath(study_path))
    output = dict(data.get("output") or {})
    axes = list(output.get("report_axes") or [])
    if own is not _UNSET:
        if own is not None:
            problem = check_own(own)
            if problem:
                return new_study.Result(message=problem)
        for n in [n for n, sp in layers.items() if _is_vector(sp)]:
            layers.pop(n)
            if f"{n}_class" in axes:
                axes.remove(f"{n}_class")
        if own is not None:
            sp = {"backend": OWN_BACKEND,
                  "path": new_study.bring_in(study_dir, own.path, True),
                  "field": own.field}
            if own.layer:
                sp["layer"] = own.layer
            if own.bins:
                sp["bins"] = own.bins
                if own.labels:
                    sp["labels"] = list(own.labels)
            if own.role == REPORT:
                sp["role"] = REPORT
                if "stratum" not in axes:
                    axes.insert(0, "stratum")
                axes.append(own.axis)
            layers[own.name] = sp
    other_design = sum(
        1 for n, sp in layers.items() if n not in cat
        and isinstance(sp, dict) and sp.get("role", DESIGN) == DESIGN)
    problem = check_choices(choices, other_design)
    if problem:
        return new_study.Result(message=problem)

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
        if own is not _UNSET:
            _write_sidecar(study_dir, own)
        res.message = "Groups saved."
    return res
