# SPDX-License-Identifier: GPL-2.0-or-later
"""Thin, lazy entry points into fairsample (the only module importing it)."""
import re


def load_and_validate(path):
    """Load a study config and return ``(cfg, notes)``; never runs anything."""
    from fairsample.config import load_config, validate_config
    cfg = load_config(path)
    return cfg, plain_notes(validate_config(cfg))


_UNKNOWN_TARGET = re.compile(
    r"design\.audit_target (['\"])(?P<name>.*?)\1 is an unknown product")


_AFTER_DRAW = re.compile(
    r"an? (?P<task>classification|semantic|instance) audit needs "
    r"audit\.(labels|reference)")
_NO_LABELS_FILE = re.compile(r"audit\.labels: no file at (?P<path>.+?) yet")

# What the check needs from the Label step, per task (shown before the draw).
_AFTER_DRAW_TEXT = {
    "classification": "After the draw, give the checked class of every "
                      "sampled place on the Label step. Run check needs "
                      "it; drawing the sample does not.",
    "semantic": "After the draw, label the points of every sampled place "
                "on the Label step. Run check needs them; drawing the "
                "sample does not.",
    "instance": "After the draw, draw the buildings of every sampled place "
                "on the Label step, or choose a reference file on the "
                "Product step. Run check needs them; drawing the sample does not.",
}


def plain_notes(notes):
    """Library warnings in words a field team can act on. Only the wording
    changes; every warning is kept (a note is never dropped)."""
    out = []
    for n in notes:
        n = str(n)
        m = _UNKNOWN_TARGET.search(n)
        if m:
            n = (f"FairSample does not know what '{m['name']}' was made "
                 "from. On the Product step, open 'Advanced: random seed, "
                 "dataset sources, cores' and fill in 'What was this dataset made "
                 "from?', so FairSample can warn you if a group layer was "
                 "made from the same source.")
        m = _AFTER_DRAW.search(n)
        if m:
            n = _AFTER_DRAW_TEXT[m["task"]]
        m = _NO_LABELS_FILE.search(n)
        if m:
            n = (f"The labels file {m['path']} does not exist yet. Save the "
                 "labels on the Label step before Run check.")
        out.append(n)
    return out


def run(cfg, stage="design", log=None, on_event=None, should_cancel=None):
    """Synchronous and slow: call from a worker (QgsTask), not the UI thread.

    ``on_event`` / ``should_cancel`` are the library's progress and
    cancellation channels (fairsample.progress)."""
    from fairsample.config import run as _run
    kw = {} if log is None else {"log": log}
    return _run(cfg, stage=stage, on_event=on_event,
                should_cancel=should_cancel, **kw)


def read_sample(path):
    """Read an exported design CSV (``<name>_design.csv``) as the sample."""
    import pandas as pd
    return pd.read_csv(path)


def load_labels(path, sample, on="unit_id", layer=None):
    """``fairsample.io.load_labels``: refuses mismatched joins (ValueError)."""
    from fairsample.io import load_labels as _load
    return _load(path, sample, on=on, layer=layer)


def filter_by_confidence(src, dst, column, minimum):
    """Keep features with ``column >= minimum``; write them to ``dst``.
    Returns ``(kept, total)``. A row subset only: no statistics."""
    import geopandas as gpd
    gdf = gpd.read_file(src)
    if column not in gdf.columns:
        raise KeyError(column)
    kept = gdf[gdf[column] >= minimum]
    kept.to_file(dst, driver="GPKG")
    return len(kept), len(gdf)


def budget_table(cfg, n_strata=None):
    """Labelling budget for ``cfg``: ``(n_strata, assumed, rows, total)``.

    ``rows`` are the library's ``budget_advice`` rows (dicts); ``total`` is
    ``ctx.budget_for(n_strata)``. When ``n_strata`` is None the count is
    estimated from the config as ``fairsample budget`` does; ``assumed`` is
    True then (the real count is only known after the frame is built)."""
    from fairsample.strata.recipes import budget_advice
    ctx = cfg.context()
    assumed = n_strata is None
    if assumed:
        fc = cfg.strata["from_counts"]
        n_strata = ((int(fc.get("bins", 3)) + (1 if fc.get("zero_label") else 0))
                    if fc else len(cfg.strata["layers"] or {}) or 3)
    table = budget_advice(n_strata, assumed_accuracy=ctx.assumed_accuracy)
    return (n_strata, assumed, table.to_dict("records"),
            ctx.budget_for(n_strata), ctx)
