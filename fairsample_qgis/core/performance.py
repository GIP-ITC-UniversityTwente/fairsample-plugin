# SPDX-License-Identifier: GPL-2.0-or-later
"""'Use up to N cores' (ADR-19): ``audit.n_jobs``. No Qt.

In the library ``audit.n_jobs`` is the number of threads that match tiles at
once (default 1, a whole number >= 1; ``run`` passes it to the measure stage
only, so the design stage is not affected and only the Check page offers it).
The plugin offers 1 up to cores - 1, so the PC stays usable. Saved through
``new_study._write_validated``.
"""
from __future__ import annotations

import os

import yaml

from . import map_reference, new_study, study_file

DEFAULT_JOBS = 1     # the library default for audit.n_jobs
HINT = ("Fewer cores is slower but leaves the PC usable. More cores do not "
        "use more memory.")


def max_cores(cpu_count=None) -> int:
    n = cpu_count if cpu_count is not None else os.cpu_count()
    return max(1, int(n or 1) - 1)


def choices(cpu_count=None) -> list:
    return list(range(1, max_cores(cpu_count) + 1))


def read_cores(study_path, cpu_count=None) -> int:
    """Saved ``audit.n_jobs`` (kept within what this PC offers), else the
    library default."""
    text, bad = study_file.read_text(study_path)
    if bad:
        return DEFAULT_JOBS
    try:
        a = (yaml.safe_load(text) or {}).get("audit") or {}
    except yaml.YAMLError:
        return DEFAULT_JOBS
    n = a.get("n_jobs", DEFAULT_JOBS)
    if isinstance(n, bool) or not isinstance(n, int) or n < 1:
        return DEFAULT_JOBS
    return min(n, max_cores(cpu_count))


def apply_cores(study_path, n, cpu_count=None) -> new_study.Result:
    """Write ``audit.n_jobs``; validate; save."""
    if isinstance(n, bool) or not isinstance(n, int) \
            or n not in choices(cpu_count):
        return new_study.Result(
            message=f"Choose between 1 and {max_cores(cpu_count)} cores.")
    study_path = str(study_path)
    try:
        text, bad = study_file.read_text(study_path)
        if bad:
            return new_study.Result(message=bad)
        data = yaml.safe_load(text) or {}
    except (OSError, yaml.YAMLError) as exc:
        return new_study.Result(
            message="The study settings could not be read: "
            f"{map_reference.plain_problems(exc)}")
    audit = dict(data.get("audit") or {})
    audit["n_jobs"] = n
    data["audit"] = audit
    res = new_study._write_validated(study_path, data)
    if res.ok:
        res.message = "Cores saved."
    return res
