import importlib
import re
from decimal import Decimal, InvalidOperation
from urllib.parse import parse_qs, urlsplit

from kavach.facts import Severity, run_rules

URI_RE = re.compile(r"\bupi://[^\s<>\"']+", re.I)
FIELDS = ("pa", "pn", "am", "cu", "tn", "mc", "mode")
# UPI is India's, so the payee words live in the India pack ("in" is a keyword, hence importlib).
OFFICIAL_WORDS = re.compile(importlib.import_module("kavach.packs.in").UPI_OFFICIAL_WORDS, re.I)


def format_inr(amount):
    """Indian digit grouping: 123456.5 -> '₹1,23,456.50'."""
    amount = Decimal(amount).quantize(Decimal("0.01"))
    rupees, paise = divmod(int(amount * 100), 100)
    digits = str(rupees)
    head, tail = digits[:-3], digits[-3:]
    while len(head) > 2:
        tail = head[-2:] + "," + tail
        head = head[:-2]
    grouped = f"{head},{tail}" if head else tail
    return f"₹{grouped}" + (f".{paise:02d}" if paise else "")


def parse(uri):
    """Return the UPI fields of a upi://pay URI, or None if it is not one."""
    try:
        parts = urlsplit(uri.strip())
    except ValueError:
        return None
    if parts.scheme.lower() != "upi" or parts.netloc.lower() != "pay":
        return None
    query = parse_qs(parts.query, keep_blank_values=True)
    if any(len(query.get(k, [])) > 1 for k in FIELDS):  # apps disagree on which one counts
        return None
    return {k: query[k][0].strip() if k in query else None for k in FIELDS}


def _amount(p):
    try:
        value = Decimal(p["am"])
    except (InvalidOperation, TypeError):
        return None
    # a lakh crore is far past any UPI limit; huge values like 1e400 also break the rupee formatting
    return value if value.is_finite() and 0 < value < Decimal("1e12") else None


def _payee(p):
    return {"pa": p["pa"], "pn": p["pn"] or "none given"}


RULES = [
    ("upi.malformed", Severity.CAUTION,
     lambda p: {"uri": p["raw"]} if not p["ok"] else None,
     "This is not a valid UPI payment code ({uri}). Do not pay through it."),
    ("upi.scan_to_pay", Severity.DANGER,
     lambda p: {**_payee(p), "am": p["am"], "amount": format_inr(_amount(p))} if p["ok"] and _amount(p) else None,
     "Scanning this QR SENDS {amount} to {pa} (name: {pn}). You never scan a QR to receive money."),
    ("upi.pays_out", Severity.INFO,
     lambda p: _payee(p) if p["ok"] and not _amount(p) else None,
     "Scanning this QR pays money to {pa} (name: {pn}). A QR can never put money into your account."),
    ("upi.bad_amount", Severity.CAUTION,
     lambda p: {"am": p["am"]} if p["ok"] and p["am"] and not _amount(p) else None,
     "The amount field is not a real amount ({am})."),
    ("upi.no_name", Severity.CAUTION,
     lambda p: {"pa": p["pa"]} if p["ok"] and not p["pn"] else None,
     "The payee {pa} gives no name. Real shops and billers show their name."),
    ("upi.official_name", Severity.CAUTION,
     lambda p: {"pa": p["pa"], "pn": p["pn"]}
     if p["ok"] and p["pn"] and OFFICIAL_WORDS.search(p["pn"]) else None,
     "The payee calls itself '{pn}', but the money goes to the UPI ID {pa}. "
     "Banks and government offices do not send refunds or rewards by QR."),
    ("upi.foreign_currency", Severity.CAUTION,
     lambda p: {"cu": p["cu"]} if p["ok"] and p["cu"] and p["cu"].upper() != "INR" else None,
     "The currency is {cu}, not INR. Indian UPI payments are always in rupees."),
    ("upi.merchant", Severity.INFO,
     lambda p: {"mc": p["mc"]} if p["ok"] and p["mc"] and p["mc"] != "0000" else None,
     "The payee has a merchant category code ({mc}), so it is set up as a business."),
    ("upi.personal", Severity.INFO,
     lambda p: {"pa": p["pa"]} if p["ok"] and (not p["mc"] or p["mc"] == "0000") else None,
     "{pa} has no merchant code, so it is most likely a personal account, not a registered shop."),
]


def analyze_uri(uri):
    fields = parse(uri) or dict.fromkeys(FIELDS)
    ok = bool(fields["pa"]) and re.fullmatch(r"[\w.\-]+@[A-Za-z]+", fields["pa"]) is not None
    return run_rules(RULES, {**fields, "raw": uri.strip()[:80], "ok": ok})


def decode_qr(path):
    """Return the text of the first QR code in the image, or None."""
    import cv2  # here, not at the top, so the engine imports without OpenCV (Pyodide in the browser)

    image = cv2.imread(str(path))
    if image is None:
        return None
    text, _, _ = cv2.QRCodeDetector().detectAndDecode(image)
    return text or None
