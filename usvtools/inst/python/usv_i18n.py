"""Language of the program's texts (interface, messages, results tables): Spanish, English or Portuguese.

Spanish is the source language: each text is written in Spanish in the code, tr("texto {n}", n=3) looks it up in
translations.json ({spanish: {"en": ..., "pt": ...}}) and fills in the {placeholders}. The same file is read by the R package
(usvtools:::.tr). Names of results tables and of their columns are also translated with tr() when they are saved."""
import json, os
LANGS = {"es": "Español", "en": "English", "pt": "Português"}
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "translations.json"), encoding="utf-8") as _fh: _T = json.load(_fh)
_lang = "es"


def set_lang(lang):
    global _lang
    if lang not in LANGS: raise ValueError(f"language must be one of {list(LANGS)}")
    _lang = lang


def get_lang():
    return _lang


def tr(text, **kw):
    s = text if _lang == "es" else _T.get(text, {}).get(_lang, text)
    return s.format(**kw) if kw else s


def system_lang():
    """language of the computer (es / pt, English for any other)"""
    code = ""
    try:
        import sys, locale
        if sys.platform.startswith("win"):
            import ctypes
            code = locale.windows_locale.get(ctypes.windll.kernel32.GetUserDefaultUILanguage(), "")
        else:
            code = os.environ.get("LC_ALL") or os.environ.get("LC_MESSAGES") or os.environ.get("LANG") or ""
    except Exception:
        pass
    return code[:2].lower() if code[:2].lower() in ("es", "pt") else "en"
