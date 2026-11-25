# SPDX-License-Identifier: GPL-2.0-or-later
"""Plain instructions for a build that cannot install packages itself. No Qt, no qgis.

The official build (plugins.qgis.org) never downloads or installs anything. When packages
are missing it shows this text. The two addresses are settings: they are empty until the
user guide and the offline pack have a public home (nothing here is invented).
"""
from html import escape

USER_GUIDE_URL = ""       # TODO(owner): where docs/User_Guide.md is published (install section)
OFFLINE_PACK_URL = ""     # TODO(owner): where the offline pack zip is hosted

NOT_PUBLISHED = "address not published yet: ask your FairSample contact"


def _where(url):
    return url if url else NOT_PUBLISHED


def instructions(missing_names, folder):
    """Plain-text steps for the user (also used in tests and the report)."""
    what = ", ".join(missing_names) if missing_names else "some packages"
    return (
        f"FairSample needs packages that QGIS does not include ({what}). This version of "
        "the plugin does not install them for you. To add them:\n"
        f"1. Get the FairSample offline pack ({_where(OFFLINE_PACK_URL)}).\n"
        f"2. Follow the Install section of the user guide ({_where(USER_GUIDE_URL)}).\n"
        "3. Restart QGIS, then open Settings > Check installation and press Check again.\n"
        f"The packages belong in this folder: {folder}")


def instructions_html(missing_names, folder):
    """Same text as HTML, with the addresses as links when they are set."""
    text = escape(instructions(missing_names, folder))
    for url in (OFFLINE_PACK_URL, USER_GUIDE_URL):
        if url:
            text = text.replace(escape(url), f'<a href="{escape(url, quote=True)}">'
                                f"{escape(url)}</a>")
    return text.replace("\n", "<br>")
