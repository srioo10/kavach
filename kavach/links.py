import ipaddress
import re
from urllib.parse import urlsplit

from kavach.facts import Severity, run_rules

# shortcut: hand-kept list of real Indian bank/gov/payment sites; upgrade to a maintained list before launch.
OFFICIAL = {
    "sbi.co.in": "SBI", "onlinesbi.sbi": "SBI", "sbi.bank.in": "SBI", "sbicard.com": "SBI Card",
    "hdfcbank.com": "HDFC Bank", "hdfc.bank.in": "HDFC Bank", "icicibank.com": "ICICI Bank",
    "icici.bank.in": "ICICI Bank", "axisbank.com": "Axis Bank", "kotak.com": "Kotak Mahindra Bank",
    "parivahan.gov.in": "Parivahan (e-challan)", "incometax.gov.in": "Income Tax Department",
    "uidai.gov.in": "UIDAI (Aadhaar)", "npci.org.in": "NPCI", "indiapost.gov.in": "India Post",
    "rbi.org.in": "RBI", "paytm.com": "Paytm", "phonepe.com": "PhonePe",
    "play.google.com": "Google Play Store", "apps.apple.com": "Apple App Store",
}
BRANDS = ["sbi", "hdfc", "icici", "axis", "kotak", "parivahan", "echallan", "incometax", "uidai",
          "aadhaar", "npci", "indiapost", "rbi", "paytm", "phonepe"]
SHORTENERS = {"bit.ly", "tinyurl.com", "cutt.ly", "rb.gy", "is.gd", "t.ly", "shorturl.at", "tiny.cc",
              "goo.gl", "ow.ly", "s.id", "rebrand.ly", "v.gd", "t.co"}
TWO_PART_SUFFIXES = {"co.in", "gov.in", "org.in", "net.in", "ac.in", "nic.in", "bank.in", "co.uk"}
# Without a scheme, only accept these endings so "Rs.500.Do" or "Dear Customer.Your" is not read as a link.
BARE_TLDS = "in|com|org|net|ly|gl|gd|at|cc|co|id|me|io|info|xyz|top|site|online|live|link|app|sbi|bank|apk|shop|vip|club"
URL_RE = re.compile(
    rf"(?:https?://[^\s<>\"']+|\b(?:www\.)?(?:[a-z0-9-]+\.)+(?:{BARE_TLDS})\b(?:/[^\s<>\"']*)?)", re.I)


def find_urls(text):
    return [u.rstrip(".,;:!?)]'\"") for u in URL_RE.findall(text)]


def _registered(host):
    labels = host.split(".")
    n = 3 if ".".join(labels[-2:]) in TWO_PART_SUFFIXES else 2
    return ".".join(labels[-n:])


def _official(host):
    return next((d for d in OFFICIAL if host == d or host.endswith("." + d)), None)


def _distance(a, b):
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, cb in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (ca != cb))
    return row[-1]


def _lookalike(c):
    """Which official domain this host pretends to be: punycode, a near-miss spelling, or the real name as a subdomain."""
    host = c["host"]
    if c["official"] or c["ip"]:
        return None
    reg = _registered(host)
    for domain in OFFICIAL:
        if domain in host:
            return {"host": host, "imitates": domain, "trick": f"puts {domain} in front of the real site, {reg}"}
        name, real = reg.split(".")[0], domain.split(".")[0]
        if len(real) >= 6 and _distance(name, real) <= 2:
            trick = "uses the same name with a different ending" if name == real else "is spelled almost like it"
            return {"host": host, "imitates": domain, "trick": trick}
    if "xn--" in host:
        return {"host": host, "imitates": "a familiar name", "trick": "uses look-alike non-English letters (punycode)"}
    return None


def _brand(c):
    if c["official"] or c["ip"] or _lookalike(c):
        return None
    tokens = re.split(r"[.\-]", c["host"])
    hit = next((b for b in BRANDS for t in tokens if t.startswith(b) or t.endswith(b) or (len(b) >= 5 and b in t)), None)
    return {"host": c["host"], "brand": hit} if hit else None


RULES = [
    ("link.official", Severity.INFO,
     lambda c: {"url": c["url"], "host": c["host"], "owner": OFFICIAL[c["official"]]} if c["official"] else None,
     "{host} is a real {owner} website."),
    ("link.apk", Severity.DANGER,
     lambda c: {"url": c["url"]} if c["path"].lower().endswith(".apk") else None,
     "The link {url} downloads an Android app file (.apk). Banks never send apps by SMS; this is how phones get taken over."),
    ("link.raw_ip", Severity.DANGER,
     lambda c: {"host": c["host"]} if c["ip"] else None,
     "The link goes to a bare number address ({host}) instead of a named website. Real companies do not do this."),
    ("link.lookalike", Severity.DANGER, _lookalike,
     "{host} pretends to be {imitates}: it {trick}."),
    ("link.brand_name", Severity.CAUTION, _brand,
     "{host} uses the name '{brand}' but is not on our list of that company's real websites."),
    ("link.shortener", Severity.CAUTION,
     lambda c: {"host": c["host"]} if c["host"] in SHORTENERS else None,
     "The link uses a short-link service ({host}) that hides where it really goes."),
]


def analyze_url(url):
    parts = urlsplit(url if "://" in url else "http://" + url)
    host = (parts.hostname or "").lower().removeprefix("www.")
    try:
        ipaddress.ip_address(host)
        ip = True
    except ValueError:
        ip = False
    return run_rules(RULES, {"url": url, "host": host, "path": parts.path, "ip": ip, "official": _official(host)})


def analyze_text(text):
    return [fact for url in dict.fromkeys(find_urls(text)) for fact in analyze_url(url)]
