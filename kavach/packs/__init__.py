"""Region packs. A pack is a data module: no code paths of its own. Every pack is active at once, because a
message can come from anywhere. Names a pack may define (all optional):

LANGS      [(lang, regex)]          language detection, tried in pack order; "en" is the fallback
NEGATIONS  [(regex, side)]          warnings that cancel a lure ("do not share"); side is before, after or next
LURES      {fact id: {lang: regex}} lure wording; the fact ids, severities and sentences live in kavach/sms.py
OFFICIAL   {domain: owner}          real websites
BRANDS     [name]                   names scam domains borrow
SUFFIXES   {suffix}                 two-part public suffixes (co.uk) so example.co.uk is read as one site
TLDS       [tld]                    endings accepted for links written without http://
"""
import importlib

# shortcut: hand-kept list, the same one is in web/app.js ENGINE and web/sw.js SHELL; add a new pack in all three.
CODES = ["intl", "in", "us", "gb", "br", "es"]
PACKS = [importlib.import_module(f"kavach.packs.{code}") for code in CODES]


def gather(name):
    """Every pack's items for one name, in pack order (list items, or a dict's (key, value) pairs)."""
    out = []
    for pack in PACKS:
        value = getattr(pack, name, ())
        out.extend(value.items() if isinstance(value, dict) else value)
    return out
