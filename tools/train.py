"""Trains the word model in kavach/weights.py and measures the whole engine.

    python tools/train.py <folder>            # needs scikit-learn; the folder holds the downloads listed below
    python tools/train.py <folder> --check    # a quick look while tuning
    python tools/train.py <folder> --test     # the final score, on messages that were never used for anything else

ss_train.csv, ss_val.csv, ss_test.csv   huggingface.co/datasets/rasheq/scam-shield-sms (CC BY 4.0): reported scam texts
                                        (IMC 2025, NCSU), chats, and written examples. Its test part is real messages only,
                                        and shares no template with the training part.
inbox.csv                               huggingface.co/datasets/gandharvbakshi/SMS-dataset-sample-10k: one real Indian inbox,
                                        full of bank alerts and OTPs. Half trains, half tests, split by template.
"""
import csv, hashlib, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
csv.field_size_limit(10**8)
FOLDS = 4


def rows(f): return list(csv.DictReader(open(f, encoding="utf-8", errors="replace")))
def bucket(text, n): return int(hashlib.md5(" ".join(re.sub(r"\S*\d\S*", "0", text.lower()).split()[:7]).encode()).hexdigest(), 16) % n


def filled(text):
    """The data hides links and numbers behind <URL> and <NUMBER>. Put plain ones back."""
    text = re.sub(r"<(PHONE_NUMBER|NUMBER)>", "98765", text.replace("<URL>", "http://kx7q-info.top/a"))
    return re.sub(r"<[A-Z_]+>", " ", text)


def shield(folder, part, channels=("sms",)): return [(filled(r["text"]), r["label"], r["origin"]) for r in rows(folder / f"ss_{part}.csv") if r["channel"] in channels]


def inbox(folder, half):
    seen, out = set(), []
    for r in rows(folder / "inbox.csv"):
        text = r["sms_text"].strip(); key = re.sub(r"\d", "0", text.lower())
        if r["is_phishing_original"] == "False" and len(text.split()) > 2 and key not in seen and bucket(text, 2) == half: seen.add(key); out.append(text)
    return out


def fit(texts, labels, weights):
    from sklearn.feature_extraction.text import CountVectorizer
    from sklearn.linear_model import LogisticRegression
    from kavach.packs import gather
    from kavach.reads import pieces
    names = set(gather("BRANDS")) | {"icici", "axis", "airtel", "jio", "vodafone", "citi", "chase", "citibank", "flipkart", "swiggy", "zomato", "vi", "kotak", "gandharv"}      # a scam can use any of them
    counts = CountVectorizer(analyzer=lambda t: [p for p in pieces(t) if not names & set(p.split())], binary=True, min_df=15); x = counts.fit_transform(texts)
    m = LogisticRegression(C=0.3, max_iter=400, solver="liblinear").fit(x, labels, sample_weight=weights)
    w = {p: round(100 * float(v)) for p, v in zip(counts.get_feature_names_out(), m.coef_[0]) if abs(v) >= 0.1}
    return round(100 * float(m.intercept_[0])), w


def scored(base, w, texts):
    from kavach.reads import pieces
    return [(base + sum(w.get(p, 0) for p in pieces(t))) / 100 for t in texts]


def report(groups):
    from kavach import analyze
    for name, texts in groups.items():
        got = [int(analyze(t).level) for t in texts]; n = len(got)
        print(f"{name:28} {n:5} messages   warned {100 * sum(g > 0 for g in got) / n:5.1f}%   called danger {100 * sum(g > 1 for g in got) / n:5.1f}%")


def groups(folder, part, half):
    s = shield(folder, part)
    return {"reported scams": [t for t, l, _ in s if l == "scam"], "ads": [t for t, l, _ in s if l == "spam"], "chats and other safe texts": [t for t, l, _ in s if l == "safe"],
            "a real inbox": inbox(folder, half)}


def main():
    folder = Path(sys.argv[1])
    if "--test" in sys.argv: report(groups(folder, "test", 1)); return
    if "--check" in sys.argv: report(groups(folder, "val", 0)); return      # for tuning; the model has seen this half of the inbox
    import numpy as np
    s = shield(folder, "train", ("sms", "chat")); real = inbox(folder, 0)
    texts = [t for t, _, _ in s] + real; labels = np.array([int(l == "scam") for _, l, _ in s] + [0] * len(real))
    weights = np.array([{"real": 1, "written": 0.5, "translated": 0.7}[o] for _, _, o in s] + [2] * len(real))
    fold = np.array([bucket(t, 2 * FOLDS) // 2 for t in real]); safe = []
    for f in range(FOLDS):                                        # each inbox message is judged by a model that didn't see its template
        keep = np.r_[np.ones(len(s), bool), fold != f]
        safe += scored(*fit([t for t, k in zip(texts, keep) if k], labels[keep], weights[keep]), [t for t, g in zip(real, fold) if g == f])
    base, w = fit(texts, labels, weights)
    chats = scored(base, w, groups(folder, "val", 0)["chats and other safe texts"])
    cut = lambda share: round(float(max(np.quantile(safe, 1 - share), np.quantile(chats, 1 - share))), 2)
    body = ",\n".join(f'    "{p}": {v}' for p, v in sorted(w.items()))
    (ROOT / "kavach/weights.py").write_text(f'"""Made by tools/train.py. Weights are hundredths; above 0 means "seen in scams"."""\nBASE, MAYBE, SURE = {base}, {cut(0.01)}, {cut(0.002)}\nWEIGHTS = {{\n{body}\n}}\n')
    print(len(w), "weights, thresholds", cut(0.01), cut(0.002))


if __name__ == "__main__": main()
