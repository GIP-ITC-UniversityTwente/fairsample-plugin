# SPDX-License-Identifier: GPL-2.0-or-later
"""Which build this is. The source tree says "source"; scripts/make_plugin_zip.py
replaces this file in the zip with "official" (plugins.qgis.org, no install code) or
"field" (ITC / 510, with the installer). Shown in the health report."""
FLAVOUR = "source"
