"""United States: unpaid tolls, fake jobs, US banks, USPS and IRS sites. Sources: docs/packs/us.md.
Parcel, tax-refund and bank-alert wording shared with other English countries is in intl.py."""

GAP = r"\W+(?:\w+\W+){0,%d}?"
TOLL_BRANDS = r"(?:e-?z ?pass|sunpass|fastrak|txtag|peach pass|i-pass|the toll roads)"

LURES = {
    # FBI IC3 I-041224-PSA quotes "an outstanding toll amount of $12.51 ... To avoid a late fee"; FTC names
    # SunPass and FasTrak. The brand alone is not a lure: real toll accounts text statements too.
    "sms.toll": {
        "en": r"\b(unpaid|outstanding|overdue|pending) tolls?\b|\btolls? (?:balance|amount|due|bill|invoice|violation)\b"
              r"|\b" + TOLL_BRANDS + r"\b" + GAP % 6 + r"(unpaid|outstanding|balance|overdue|late fee)\b",
    },
    # FTC job scams: "work from home with little time and effort", task jobs rating products or apps
    "sms.job_offer": {
        "en": r"\b(work from home|remote (?:job|work|position)|part[- ]time (?:job|work|position))\b[^.!?\n]{0,80}?"
              r"(\bearn\b|\$\d|\bper (?:day|hour|week)\b|\ba day\b)"
              r"|\b(?:earn|make)\s+(?:up to\s+)?\$\d[\d,]*(?:\s*-\s*\$?\d[\d,]*)?\s*(?:per|a|/)\s*(?:day|hour|week)\b"
              r"|\b(?:rating|rate|liking|like) (?:products|apps|videos)\b|\bbe your own boss\b",
    },
}

# Checked Dec 12 2026: each resolves to the brand's own site (sunpass.com answers 403 to scripts but is the
# real Florida toll site).
OFFICIAL = {
    "usps.com": "USPS", "irs.gov": "IRS", "sunpass.com": "SunPass", "bayareafastrak.org": "FasTrak (Bay Area)",
    "e-zpassiag.com": "E-ZPass Group", "e-zpassny.com": "E-ZPass New York", "chase.com": "Chase",
    "bankofamerica.com": "Bank of America", "wellsfargo.com": "Wells Fargo", "paypal.com": "PayPal",
    "paypal.me": "PayPal",
}
BRANDS = ["usps", "irs", "sunpass", "fastrak", "ezpass", "e-zpass", "chase", "wellsfargo", "bankofamerica", "paypal"]
TLDS = ["us", "gov"]
