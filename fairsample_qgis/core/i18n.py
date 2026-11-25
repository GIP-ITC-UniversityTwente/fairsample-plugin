# SPDX-License-Identifier: GPL-2.0-or-later
"""Translation hook for the Qt-free core (English text is the key).

No Qt here. The GUI hands in its translate function once (``gui/i18n.py``);
without one the English text is returned unchanged, so tests and scripts see
the same words as before.

- ``tr_noop(text)`` marks a constant for translation and returns it as is.
- ``tr(text)`` translates at the moment the text is shown.
"""
_translator = None


def set_translator(fn):
    global _translator
    _translator = fn


def tr(text):
    return _translator(text) if _translator and text else text


def tr_noop(text):
    return text


LANGUAGES = ("fr", "es", "pt", "nl")   # besides English, the base language
FILE_STEM = "fairsample_qgis_"          # i18n/fairsample_qgis_<lang>.qm


def language_for(locale):
    """'pt_BR' / 'fr-CA' / 'NL' -> 'pt' / 'fr' / 'nl'; None for English or any
    language the plugin has no translation for."""
    code = str(locale or "").replace("-", "_").split("_")[0].strip().lower()
    return code if code in LANGUAGES else None
