# SPDX-License-Identifier: GPL-2.0-or-later
"""core/freshness: warn when the loaded fairsample is not the installed one.

Run: python tests/core/test_freshness.py (or pytest).
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from fairsample_qgis.core import freshness as f  # noqa: E402

A = "a248f1d07085490328f467ab35c409fd097f80aa"
B = "db20943044c2dffef64d9f43848f7273e88b40cc"


def _with_loaded(value, fn):
    had = hasattr(sys, f.LOADED)
    old = getattr(sys, f.LOADED, None)
    if value is None:
        if had:
            delattr(sys, f.LOADED)
    else:
        setattr(sys, f.LOADED, value)
    try:
        return fn()
    finally:
        if had:
            setattr(sys, f.LOADED, old)
        elif hasattr(sys, f.LOADED):
            delattr(sys, f.LOADED)


def test_stale_when_disk_is_newer():
    msg = _with_loaded(A, lambda: f.stale(
        modules={"fairsample": object()}, reader=lambda: ("git", B)))
    assert "a248f1d" in msg and "db20943" in msg and "Restart QGIS" in msg


def test_quiet_cases():
    loaded = {"fairsample": object()}
    same = _with_loaded(B, lambda: f.stale(loaded, lambda: ("git", B)))
    not_imported = _with_loaded(A, lambda: f.stale({}, lambda: ("git", B)))
    unknown = _with_loaded(None, lambda: f.stale(loaded, lambda: ("git", B)))
    editable = _with_loaded(A, lambda: f.stale(loaded,
                                               lambda: ("editable", "")))
    assert same == not_imported == unknown == editable == ""


def test_reader_error_is_quiet():
    def boom():
        raise OSError("x")
    assert f.disk_commit(boom) == ""


def test_finder_notes_first_import_only():
    def run():
        fd = f._Finder()
        orig = f.disk_commit
        f.disk_commit = lambda reader=None: B
        try:
            assert fd.find_spec("numpy") is None
            assert not hasattr(sys, f.LOADED)
            assert fd.find_spec("fairsample") is None   # import goes on
            assert getattr(sys, f.LOADED) == B
            f.disk_commit = lambda reader=None: A
            fd.find_spec("fairsample")
            assert getattr(sys, f.LOADED) == B          # first one kept
        finally:
            f.disk_commit = orig
    _with_loaded(None, run)


def test_add_hook_skips_when_already_imported():
    n = len(sys.meta_path)
    had = getattr(sys, f.FINDER, None)
    if had:
        delattr(sys, f.FINDER)
    try:
        f.add_hook(modules={"fairsample": object()})
        assert len(sys.meta_path) == n
    finally:
        if had:
            setattr(sys, f.FINDER, had)


if __name__ == "__main__":
    for k, v in list(globals().items()):
        if k.startswith("test_"):
            v()
    print("OK")
