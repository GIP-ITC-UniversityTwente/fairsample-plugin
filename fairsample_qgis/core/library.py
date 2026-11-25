# SPDX-License-Identifier: GPL-2.0-or-later
"""Thin, lazy entry points into fairsample (the only module importing it)."""


def load_and_validate(path):
    """Load a study config and return ``(cfg, notes)``; never runs anything."""
    from fairsample.config import load_config, validate_config
    cfg = load_config(path)
    return cfg, list(validate_config(cfg))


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
