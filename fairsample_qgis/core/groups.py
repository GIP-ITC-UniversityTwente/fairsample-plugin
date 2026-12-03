# SPDX-License-Identifier: GPL-2.0-or-later
"""Step 3 Groups: which communities to compare. No Qt.

The layer catalogue is DATA (``catalogue()``, a list of entries). Which layers
exist is read from the library: ``fairsample.strata.fetch.GHSL_PRODUCTS`` (the
ones the library downloads itself) and ``fairsample.strata.layers.CATALOGUE``
(class tables, axis column, source, resolution, caveat). The plugin adds only
plain-language text (titles, group names, descriptions, detail names) and a
default class table. LandScan, Meta RWI and extra socio-economic layers wait
on 510 and are not offered.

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
from .i18n import tr_noop

DESIGN = "design"
REPORT = "report"
ROLE_TEXT = {DESIGN: tr_noop("Sampling and results"), REPORT: tr_noop("Results only")}
NEEDS_ONE = (tr_noop("The sample needs at least one way to split the area. Keep at "
             "least one group set to 'Sampling and results'."))
BACKEND = "ghsl"
OWN_BACKEND = "vector"
OWN_SIDECAR = "own_layers.json"   # inputs/: original layer + field per group
OWN_BINS = (2, 3, 4)
_UNSET = object()

# Plain-language text and plugin defaults per library layer id. Only text lives
# here; ids, tables and sources come from the library. ``about`` is what a
# field team must know (incl. the limits); the library's own note stays in
# ``Entry.info()`` for the (i) tip. A layer missing here falls back to the
# library's wording, so a new catalogue entry still works without code.
_TEXT = {
    "ghs_smod": {
        "title": "Settlement type",
        "hint": "city, town or rural",
        "table": "l1",
        "tables": {"l1": "Simple: city, town, rural",
                   "l2": "Detailed (8 types)"},
        "about": "Global map of cities, towns and rural areas in 1 km "
                 "squares. Small dense informal settlements inside a city "
                 "count as city; scattered hamlets count as rural.",
    },
    "ghs_built_c": {
        "title": "Building type",
        "hint": "residential low / high-rise, non-residential",
        "table": None,
        "tables": {"morphology": "Detailed (6 groups)",
                   "coarse": "Simple (4 groups)"},
        "about": "Global map of building height and use, 10 m, 2018. There "
                 "is no class for informal settlements, and low-rise homes "
                 "are the least reliable class.",
    },
}

# Plain words for the library's class labels (any layer). A label missing
# here is shown with spaces for underscores.
CLASS_TEXT = {
    # GHS-BUILT-C
    "outside_msz": "outside built-up areas",
    "open_space": "open space",
    "res_lowrise": "low-rise homes",
    "res_midrise": "mid-rise homes",
    "res_highrise": "high-rise homes",
    "residential": "homes",
    "nonresidential": "non-residential",
    # GHS-SMOD
    "town_semidense": "town",
    "very_low_density_rural": "scattered rural",
    "low_density_rural": "sparse rural",
    "rural_cluster": "village",
    "semi_dense_town": "small town",
    "dense_town": "town",
    "urban_centre": "city centre",
}


def plain_class(label) -> str:
    return CLASS_TEXT.get(str(label), str(label).replace("_", " "))


def plain_stratum(value) -> str:
    """A library stratum value in plain words: the classes of a crossed
    stratum ('open_space|city') joined with ' · '. Display only; the value
    itself is what the files and the map style use."""
    if value is None:
        return ""
    return " · ".join(plain_class(p) for p in str(value).split("|"))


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
    about: str = ""        # plain description incl. limits ('' = none)
    table_names: dict = field(default_factory=dict)    # table -> plain
    table_classes: dict = field(default_factory=dict)  # table -> labels

    def table_title(self, table) -> str:
        return self.table_names.get(table, str(table))

    def plain_categories(self, table=None) -> list:
        """Plain group names for ``table`` (None = the default table)."""
        cats = (self.table_classes.get(table) if table is not None
                else None) or self.categories
        return [plain_class(c) for c in cats]

    def info(self) -> str:
        """The (i) tip: source, resolution, year, known limits (UR-16)."""
        res = f"{self.resolution_m:g} m" if self.resolution_m else ""
        text = ", ".join(b for b in (self.source, self.version, res) if b)
        return f"{text}. {self.caveat}" if self.caveat else text


def axis_title(axis) -> str:
    """The "Groups by" choice in plain words: the layer title of a library
    axis ('morphology_class' -> 'Building type'), 'Sampling group' for the
    crossed strata, else the axis with spaces and without '_class'."""
    axis = str(axis or "")
    if axis == "stratum":
        return "Sampling group"
    for lid, text in _TEXT.items():
        try:
            if _axis_of(lid) == axis:
                return text["title"]
        except Exception:  # noqa: BLE001 - library missing: fall back
            break
    base = axis[:-len("_class")] if axis.endswith("_class") else axis
    return base.replace("_", " ").capitalize()


def _axis_of(lid) -> str:
    _products, lib = _library()
    return getattr(lib.get(lid), "axis", "") or ""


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
        text = _TEXT.get(lid, {})
        title = text.get("title", lid.replace("_", " ").capitalize())
        hint = text.get("hint", "")
        default_table = text.get("table")
        tables = list(getattr(spec, "class_tables", {}) or {})
        classes = dict(getattr(spec, "classes", None) or {})
        if default_table in tables:
            classes = dict(spec.class_tables[default_table])
        cats = _unique(classes.values())
        per_table = {t: _unique(dict(spec.class_tables[t]).values())
                     for t in tables}
        out.append(Entry(
            id=lid, title=title, hint=hint, class_tables=tables,
            default_class_table=default_table if default_table in tables
            else None, categories=cats,
            axis=getattr(spec, "axis", ""), source=getattr(spec, "source", ""),
            version=getattr(spec, "version", ""),
            resolution_m=float(getattr(spec, "native_res_m", 0) or 0),
            caveat=getattr(spec, "note", ""),
            about=text.get("about", ""),
            table_names=dict(text.get("tables", {})),
            table_classes=per_table))
    return out


def _unique(values) -> list:
    out = []
    for v in values:
        if v not in out:
            out.append(v)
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
    # Advanced: None = the library default (centroid); inputs = what the
    # layer was made from (add-only circularity declaration, #7).
    assign: str | None = None
    inputs: list = field(default_factory=list)

    @property
    def axis(self) -> str:
        return f"{self.name}_class"


ASSIGN_TEXT = {"centroid": "the area under its centre",
               "majority": "the area covering most of it"}
ASSIGN_LABEL = tr_noop("A place belongs to")
OWN_INPUTS_HINT = (tr_noop("Only if the layer was made from another map or model "
                   "(for example google_open_buildings_v3). FairSample then "
                           "warns if it is too close to the map you check. This can "
                           "only add warnings."))
MIN_LOCKED = (tr_noop("Your settings file sets strata.min_units to {n}. That number "
              "decides which groups are merged and overrides this one. "
                      "Change or remove it in the settings file."))
NEEDS_MIN = tr_noop("Give the smallest group size as a whole number, 1 or more.")


def _own_schema() -> dict:
    from fairsample.config import schema
    return schema()["strata"]["layers"]["fields"]["assign"]


def assign_values() -> list:
    """Allowed ``assign`` values, from the library schema."""
    return list(_own_schema().get("allowed") or [])


def assign_default() -> str:
    return _own_schema().get("default", "centroid")


def min_units_default() -> int:
    from fairsample.config import schema
    return int(schema()["design"]["min_units_per_stratum"]["default"])


def check_min_units(n) -> str:
    """Library rule (``DesignContext``): a whole number of at least 1."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        return NEEDS_MIN
    return ""


def read_min_units(study_path):
    """(value, locked_by). ``locked_by`` is ``strata.min_units`` when the
    file sets it: the library uses it INSTEAD of the design value when it
    crosses layers (``strata_from_recipe``: floor = min_units if not None
    else ctx.min_units_per_stratum), so the control must not pretend."""
    data, bad = _load(study_path)
    if bad:
        return min_units_default(), None
    n = (data.get("design") or {}).get("min_units_per_stratum")
    locked = (data.get("strata") or {}).get("min_units")
    return (n if isinstance(n, int) and not isinstance(n, bool)
            else min_units_default()), locked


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
    if o.assign is not None and o.assign not in assign_values():
        return "Choose how a place is matched to the layer's areas."
    if o.inputs and not all(isinstance(t, str) and t.strip()
                            for t in o.inputs):
        return "Give each source as a short name."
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
        ids = sp.get("inputs")
        return OwnLayer(
            name=n, path=os.path.normpath(
                os.path.join(study_dir, sp.get("path", ""))),
            field=sp.get("field", ""), layer=sp.get("layer"),
            role=sp.get("role", DESIGN),
            bins=bins if isinstance(bins, int) else None,
            labels=list(sp.get("labels") or []),
            source_name=meta.get("layer_name", ""),
            assign=sp.get("assign"),
            inputs=[str(t) for t in ids] if isinstance(ids, list) else [])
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


def apply_choices(study_path, choices: dict, own=_UNSET,
                  min_units=_UNSET) -> new_study.Result:
    """Write/remove the catalogue layers in ``strata.layers`` and keep
    ``output.report_axes`` in step; validate, then save.

    ``own``: left alone when omitted; None removes the own layer; an
    ``OwnLayer`` replaces it (its file is copied into ``inputs/``).
    ``min_units``: ``design.min_units_per_stratum`` (left alone when omitted;
    the library default removes the key). Refused while the file sets
    ``strata.min_units``, which would override it silently."""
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
            if own.assign and own.assign != assign_default():
                sp["assign"] = own.assign
            ids = [t.strip() for t in own.inputs or []]
            if ids:
                sp["inputs"] = ids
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
    if min_units is not _UNSET:
        problem = check_min_units(min_units)
        if problem:
            return new_study.Result(message=problem)
        if strata.get("min_units") is not None:
            return new_study.Result(
                message=MIN_LOCKED.format(n=strata["min_units"]))
        design = dict(data.get("design") or {})
        if min_units == min_units_default():
            design.pop("min_units_per_stratum", None)
        else:
            design["min_units_per_stratum"] = min_units
        data["design"] = design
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


# ---- plain names in report.html (library ``output.display_names``) --------
def display_names(data: dict) -> dict:
    """The plugin's plain names for the study ``data``, as the library's
    ``output.display_names``: axes (layer titles, 'Sampling group'), groups
    (``CLASS_TEXT`` for the classes of the catalogue layers in use) and
    classes (``audit.classes``). Only names that differ from the id."""
    strata = data.get("strata") or {}
    layers = strata.get("layers") or {}
    output = data.get("output") or {}
    axes, grps, classes = {}, {}, {}
    used = ["stratum"] + [str(a) for a in output.get("report_axes") or []]
    try:
        cat = {e.id: e for e in catalogue()}
    except Exception:  # noqa: BLE001 - library missing: no layer names
        cat = {}
    for lid in layers:
        e = cat.get(lid)
        if e is None:
            if _is_vector(layers[lid]):
                used.append(f"{lid}_class")
            continue
        if e.axis:
            used.append(e.axis)
        labels = list(e.categories)
        for t in e.table_classes.values():
            labels += t
        for c in labels:
            if plain_class(c) != str(c):
                grps[str(c)] = plain_class(c)
    for a in _unique(used):
        if axis_title(a) != a:
            axes[a] = axis_title(a)
    audit = data.get("audit") or {}
    cls = audit.get("classes")
    if not isinstance(cls, list):
        cv = audit.get("class_values")
        cls = list(cv) if isinstance(cv, dict) else []
    for c in cls:
        if plain_class(c) != str(c):
            classes[str(c)] = plain_class(c)
    return {k: v for k, v in (("axes", axes), ("groups", grps),
                              ("classes", classes)) if v}


def write_display_names(study_path) -> new_study.Result:
    """Keep ``output.display_names`` in step with the study before a run.
    The plugin's names replace the same ids; other names (hand-written) are
    kept. Writes nothing when nothing changes."""
    data, bad = _load(str(study_path))
    if bad:
        return new_study.Result(message=bad)
    output = dict(data.get("output") or {})
    old = output.get("display_names")
    old = old if isinstance(old, dict) else {}
    new = {k: dict(v) for k, v in old.items() if isinstance(v, dict)}
    for k, v in display_names(data).items():
        new.setdefault(k, {}).update(v)
    new = {k: v for k, v in new.items() if v}
    if new == old:
        return new_study.Result(ok=True, path=os.fspath(study_path))
    if new:
        output["display_names"] = new
    else:
        output.pop("display_names", None)
    data["output"] = output
    return new_study._write_validated(str(study_path), data)
