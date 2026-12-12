import re

from kavach import links
from kavach.facts import Severity, run_rules

NEGATION = re.compile(r"\b(not|never|don'?t|do not|no one|nobody)\b[^.!?\n]{0,25}$", re.I)

# (id, severity, pattern, template). A match right after "do not"/"never" is a warning, not a lure, so it is skipped.
LURES = [
    ("sms.asks_otp", Severity.DANGER,
     r"\b(share|send|tell|give|provide|forward|reply(?: with)?|enter|update)\b\W+(?:\w+\W+){0,4}?(otp|m?pin|cvv|password|one time password)\b",
     "It asks you to '{match}'. No bank, courier or government office ever asks for this."),
    ("sms.remote_app", Severity.DANGER,
     r"\b(anydesk|teamviewer|quick ?support|rustdesk|airdroid)\b",
     "It mentions '{match}', a screen-sharing app. Scammers use these to watch you type your PIN."),
    ("sms.install_app", Severity.CAUTION,
     r"\b(install|download)\b\W+(?:\w+\W+){0,4}?(app|apk|application)\b",
     "It says '{match}'. Install apps only from the Play Store, never from a message link."),
    ("sms.kyc", Severity.CAUTION,
     r"\b(kyc|pan|aadhaa?r)\b\W+(?:\w+\W+){0,5}?(expir\w*|pending|update\w*|suspend\w*|block\w*|incomplete)"
     r"|\b(update|verify|link)\b\W+(?:\w+\W+){0,3}?(kyc|pan|aadhaa?r)\b",
     "It pushes a KYC, PAN or Aadhaar update ('{match}'). Banks do not close accounts over an SMS about KYC."),
    ("sms.disconnection", Severity.CAUTION,
     r"\b(electricity|power|bijli|connection)\b\W+(?:\w+\W+){0,6}?(disconnect\w*|cut)\b",
     "It threatens a power cut ('{match}'). Electricity boards do not warn you by text with a private phone number."),
    ("sms.echallan", Severity.CAUTION,
     r"\b(e-?challan|traffic challan|traffic (?:fine|violation))\b",
     "It talks about a challan ('{match}'). Check challans only on echallan.parivahan.gov.in, typed in yourself."),
    ("sms.account_blocked", Severity.CAUTION,
     r"\b(account|a/c|card|sim|net ?banking)\b\W+(?:\w+\W+){0,4}?(blocked|suspended|deactivated|frozen|locked|closed)\b",
     "It says '{match}'. This is pressure to make you act without thinking."),
    ("sms.reward", Severity.CAUTION,
     r"\b(reward points?|cashback|lottery|you have won|kbc|prize)\b",
     "It offers '{match}'. Free money that needs you to click or pay first is the bait."),
]


def _lure(pattern):
    regex = re.compile(pattern, re.I)

    def predicate(text):
        for m in regex.finditer(text):
            if not NEGATION.search(text[max(0, m.start() - 40):m.start()]):
                return {"match": m.group(0)}
        return None
    return predicate


RULES = [(rule_id, severity, _lure(pattern), template) for rule_id, severity, pattern, template in LURES]


COMBO = [
    ("sms.lure_with_link", Severity.DANGER,
     lambda c: {"url": c["unofficial"][0], "lures": c["lures"]} if c["lures"] and c["unofficial"] else None,
     "It pressures you and then sends you to {url}, which is not an official site. This is the usual phishing pattern."),
]


def analyze_text(text):
    text = " ".join(text.split())
    facts = run_rules(RULES, links.URL_RE.sub(" ", text))  # lures are read from the words, not from inside links
    link_facts = links.analyze_text(text)
    official = {f.evidence["url"] for f in link_facts if f.id == "link.official"}
    unofficial = [u for u in links.find_urls(text) if u not in official]
    return facts + run_rules(COMBO, {"lures": [f.id for f in facts], "unofficial": unofficial}) + link_facts
