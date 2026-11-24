# SPDX-License-Identifier: GPL-2.0-or-later
"""The library pin (ADR-04). Keep in sync with plugin/requirements.txt."""

PLUGIN_VERSION = "0.1.0"
FAIRSAMPLE_REPO = "robertohuru/fairsample"
FAIRSAMPLE_REQUIRED = "29a2d920a29667c1a6ed3cbb17c7192981197a84"

# A source archive, so installing does not need git on the user's PC.
FAIRSAMPLE_URL = (f"https://github.com/{FAIRSAMPLE_REPO}/archive/"
                  f"{FAIRSAMPLE_REQUIRED}.zip")
