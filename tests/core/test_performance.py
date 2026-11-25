# SPDX-License-Identifier: GPL-2.0-or-later
"""core/performance: audit.n_jobs choices, read, validate-then-save.

Run: python tests/core/test_performance.py (or pytest).
"""
import os
import random
import sys
import tempfile

import yaml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import library, new_study  # noqa: E402
from fairsample_qgis.core import performance as pf  # noqa: E402


def _study():
    folder = os.path.join(tempfile.mkdtemp(), "s")
    res = new_study.create_study("S", folder, "SAM3 roofs",
                                 rng=random.Random(1))
    assert res.ok, res.message
    return res.path


def _load(p):
    with open(p, encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def _fake(path, n, cpus):
    orig = library.load_and_validate
    library.load_and_validate = lambda p: (None, [])
    try:
        return pf.apply_cores(path, n, cpu_count=cpus)
    finally:
        library.load_and_validate = orig


def test_choices():
    assert pf.choices(8) == [1, 2, 3, 4, 5, 6, 7]
    assert pf.choices(2) == [1]
    assert pf.choices(1) == [1]
    assert pf.choices(None) and pf.choices(None)[0] == 1
    assert pf.DEFAULT_JOBS == 1


def test_roundtrip_and_default():
    p = _study()
    assert pf.read_cores(p, 8) == 1
    res = _fake(p, 3, 8)
    assert res.ok, res.message
    assert _load(p)["audit"]["n_jobs"] == 3
    assert pf.read_cores(p, 8) == 3
    assert pf.read_cores(p, 2) == 1        # kept within this PC


def test_refused_not_saved():
    p = _study()
    before = open(p, encoding="utf-8").read()
    for bad in (0, 8, -1, 2.5, "3", True, None):
        res = _fake(p, bad, 8)
        assert not res.ok and res.message
    assert open(p, encoding="utf-8").read() == before


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
    print("OK")
