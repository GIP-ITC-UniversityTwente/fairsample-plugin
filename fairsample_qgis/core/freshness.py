# SPDX-License-Identifier: GPL-2.0-or-later
"""Is the fairsample that QGIS has loaded the one on disk?

Python keeps a library in memory once it is imported. After a Reinstall the
plugin is reloaded, but fairsample stays the old one until QGIS restarts, so
a run would use old code and its report would look unchanged.

``install()`` (at plugin load) adds an import hook that notes the installed
commit at the moment fairsample is first imported in this QGIS session. The
note lives on ``sys``, so it survives plugin reloads. ``stale()`` compares it
with the commit on disk now. When fairsample was already imported before the
hook existed (an older plugin loaded it), nothing is known and nothing is
said.
"""
import sys

from . import health
from .i18n import tr_noop

LOADED = "_fairsample_qgis_loaded"      # sys attribute: commit at import
FINDER = "_fairsample_qgis_finder"      # sys attribute: hook is installed

OLD_LIBRARY = tr_noop(
    "FairSample was updated after QGIS loaded it (loaded {loaded}, "
    "installed {disk}). This run would use the old version. Restart QGIS "
    "to use the new one.")


def disk_commit(reader=None) -> str:
    """The commit of the fairsample installed now ('' when not a git
    install: development or unknown installs are not compared)."""
    try:
        kind, commit = (reader or health.installed_commit)()
    except Exception:  # noqa: BLE001 - never break an import over this
        return ""
    return commit if kind == "git" else ""


class _Finder:
    """Meta-path hook: on the first import of fairsample, note the commit on
    disk, then let the normal import go on (returns no spec)."""
    _busy = False

    def find_spec(self, name, path=None, target=None):
        if name == "fairsample" and not hasattr(sys, LOADED) \
                and not _Finder._busy:
            _Finder._busy = True
            try:
                setattr(sys, LOADED, disk_commit())
            finally:
                _Finder._busy = False
        return None


def add_hook(modules=None):
    """Add the hook once per QGIS session; do nothing when fairsample is
    already imported (then the loaded version is unknown)."""
    modules = sys.modules if modules is None else modules
    if getattr(sys, FINDER, False) or "fairsample" in modules:
        return
    sys.meta_path.insert(0, _Finder())
    setattr(sys, FINDER, True)


def stale(modules=None, reader=None, text=OLD_LIBRARY) -> str:
    """A plain warning (``text``, translated by the caller) when the loaded
    fairsample is not the installed one, else ''."""
    modules = sys.modules if modules is None else modules
    if "fairsample" not in modules:
        return ""            # the next import reads the disk
    loaded = getattr(sys, LOADED, None)
    disk = disk_commit(reader)
    if not loaded or not disk or loaded.lower() == disk.lower():
        return ""
    return text.format(loaded=loaded[:7], disk=disk[:7])
