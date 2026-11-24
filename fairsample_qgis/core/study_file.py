# SPDX-License-Identifier: GPL-2.0-or-later
"""Read a study settings file (YAML/TOML) as text. No Qt, stdlib only.

The library's ``load_config`` reads UTF-8 only. A file saved as UTF-16
(e.g. by PowerShell ``fairsample init > study.yaml``) is still shown, but
with a plain-language problem instead of a codec error.
"""
from __future__ import annotations

import codecs

UTF16_PROBLEM = (
    "This settings file is saved as UTF-16 (PowerShell '>' does this). "
    "FairSample needs UTF-8: open it in a text editor and save it with "
    "the encoding 'UTF-8', or create it with "
    "'fairsample init | Out-File -Encoding utf8 study.yaml'.")
NOT_TEXT_PROBLEM = ("This file is not a UTF-8 text file. Save it with the "
                    "encoding 'UTF-8' and open it again.")


def read_text(path) -> tuple[str, str | None]:
    """Return (text, problem). ``problem`` is None when the library can
    read the file as it is. Raises OSError if the file cannot be opened."""
    with open(path, "rb") as fh:
        raw = fh.read()
    if raw.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        try:
            return raw.decode("utf-16"), UTF16_PROBLEM
        except UnicodeDecodeError:
            return "", UTF16_PROBLEM
    try:
        return raw.decode("utf-8-sig"), None
    except UnicodeDecodeError:
        return raw.decode("utf-8", errors="replace"), NOT_TEXT_PROBLEM
