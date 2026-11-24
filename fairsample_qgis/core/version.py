# SPDX-License-Identifier: GPL-2.0-or-later
"""The library pin (ADR-04). Keep in sync with plugin/requirements.txt."""
import os

PLUGIN_VERSION = "0.1.0"
FAIRSAMPLE_REPO = "robertohuru/fairsample"
FAIRSAMPLE_REQUIRED = "29a2d920a29667c1a6ed3cbb17c7192981197a84"

# git+ URL: works while the repo is private, using the user's git credentials
# (Git Credential Manager or SSH). Needs git on PATH. When the repo is public,
# switch to the source archive, which needs no git:
#   f"https://github.com/{FAIRSAMPLE_REPO}/archive/{FAIRSAMPLE_REQUIRED}.zip"
# FAIRSAMPLE_PIP_URL overrides it, e.g. an SSH alias:
#   git+ssh://git@<alias>/robertohuru/fairsample.git@<sha>
FAIRSAMPLE_URL = os.environ.get(
    "FAIRSAMPLE_PIP_URL",
    f"git+https://github.com/{FAIRSAMPLE_REPO}.git@{FAIRSAMPLE_REQUIRED}")
