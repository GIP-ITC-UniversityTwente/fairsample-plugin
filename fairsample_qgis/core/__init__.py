# SPDX-License-Identifier: GPL-2.0-or-later
"""Services over the fairsample library.

Pure Python: no Qt and no qgis imports, so it can be tested with plain pytest.
This package is the only place that imports ``fairsample``, and only lazily
(after the dependency check), so the plugin loads even when it is missing.
"""
