"""How much a text reads like the scam texts people report: a small word model, trained by tools/train.py.

It knows English words and pairs of words, and nothing else. No numpy, so it also runs in the browser.
"""
import re

from kavach.links import URL_RE
from kavach.weights import BASE, MAYBE, SURE, WEIGHTS

MONEY = re.compile(r"(?:\b(?:rs\.?|inr|usd|eur|gbp)|[$£€₹])\s*[\dx][\d,.x]*", re.I)


def pieces(text):
    """The words and pairs of words the model looks at. Links, amounts and numbers each become one word."""
    text = URL_RE.sub(" zlink ", text.lower().replace("’", "'"))
    text = re.sub(r"\S*\d\S*", " znum ", MONEY.sub(" zmoney ", text))
    words = re.findall(r"[a-z]+(?:'[a-z]+)?", text)
    return set(words) | {f"{a} {b}" for a, b in zip(words, words[1:])}


def score(text):
    """(score, the words that pushed it up most). Above MAYBE it is worth a warning, above SURE it is almost certain."""
    hits = {p: WEIGHTS[p] for p in pieces(text) if p in WEIGHTS}
    telling = sorted((p for p in hits if hits[p] > 0 and "z" != p[0] and " z" not in p), key=lambda p: -hits[p])
    shown = [p for i, p in enumerate(telling) if not any(set(p.split()) & set(q.split()) for q in telling[:i])]
    return (BASE + sum(hits.values())) / 100, shown[:3]


def level(text):
    """None, or the evidence for a rule."""
    s, why = score(text)
    return {"sure": s > SURE, "words": ", ".join(f"'{w}'" for w in why)} if s > MAYBE and why else None
