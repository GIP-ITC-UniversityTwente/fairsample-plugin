# SPDX-License-Identifier: GPL-2.0-or-later
"""Label rejoin as plain Python: wrap ``fairsample.io.load_labels`` and turn
its refusals into plain, actionable messages. No Qt.

The library decides what is acceptable (missing join column, duplicate ids,
labels for tiles not in the sample are errors; tiles without a label are a
warning). This module only words the outcome; it never joins or counts.
"""
from __future__ import annotations

import os
import warnings
from dataclasses import dataclass, field

from . import library

NO_LABEL_RE = " sample tiles have no label yet"


@dataclass
class LabelResult:
    ok: bool = False
    message: str = ""
    labelled: object = None          # the library's merged table
    warnings: list = field(default_factory=list)
    n_tiles: int = 0
    n_missing: int = 0               # tiles with no label yet


def plain_error(exc: BaseException, on: str = "unit_id") -> str:
    """Actionable wording for the library's refusals; detail stays in text."""
    text = str(exc).strip()
    if isinstance(exc, PermissionError):
        return ("The labels file is open in another program (often Excel). "
                "Close it and load it again.")
    if isinstance(exc, FileNotFoundError):
        return f"FairSample could not find the file: {exc.filename or text}"
    if isinstance(exc, ValueError):
        if "lack the join column" in text:
            return (f"The labels file has no '{on}' column, so labels cannot "
                    f"be matched to sample tiles. Keep the '{on}' column from "
                    "the exported sample file when you add your labels.")
        if text.startswith("duplicate"):
            return (f"Some '{on}' values appear more than once in the labels "
                    f"file ({text.split(':', 1)[-1].strip()}). Keep one row "
                    "per sample tile and load it again.")
        if "not in the sample" in text:
            return (f"{text}. These labels do not belong to this sample, so "
                    "nothing was loaded. Check that the labels file comes "
                    "from this study's exported sample, not another run.")
    return f"The labels could not be loaded: {text or type(exc).__name__}"


def load(labels_path, sample_path, on="unit_id", layer=None,
         read_sample=None, load_labels=None, label_cols=None) -> LabelResult:
    """Load ``labels_path`` and rejoin onto the sample CSV at ``sample_path``.
    ``read_sample``/``load_labels`` are replaceable in tests. ``label_cols``
    is an optional (map column, checked column) pair from the study; a missing
    one is reported as a warning here, not as a late error in the report."""
    read_sample = read_sample or library.read_sample
    load_labels = load_labels or library.load_labels
    if not labels_path or not os.path.exists(os.fspath(labels_path)):
        return LabelResult(message="Choose a labels file (CSV or a GIS "
                                   "layer) first.")
    try:
        sample = read_sample(sample_path)
    except Exception as exc:  # noqa: BLE001
        return LabelResult(message="The study's sample file could not be "
                           f"read ({plain_error(exc)}). Run the design again.")
    try:
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            merged = load_labels(labels_path, sample, on=on, layer=layer)
    except Exception as exc:  # noqa: BLE001
        return LabelResult(message=plain_error(exc, on))
    notes = [str(w.message) for w in caught]
    missing = 0
    for n in notes:
        if NO_LABEL_RE in n:
            try:
                missing = int(n.split(" ", 1)[0])
            except ValueError:
                pass
    plain = [f"{n} Interpret them or leave them out; the check uses only "
             "labelled tiles." if NO_LABEL_RE in n else n for n in notes]
    if label_cols:
        from .audit_fields import missing_label_columns
        miss = missing_label_columns(merged.columns, *label_cols)
        if miss:
            plain.append(miss)
    n_tiles = len(merged)
    return LabelResult(ok=True, labelled=merged, warnings=plain,
                       n_tiles=n_tiles, n_missing=missing,
                       message=f"{n_tiles - missing} of {n_tiles} sample "
                               "tiles have labels.")
