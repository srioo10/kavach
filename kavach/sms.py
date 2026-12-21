import re

from kavach import links, reads, upi
from kavach.facts import Severity, run_rules
from kavach.packs import gather

CHECK = " Check it in the official app or website, not via the link or number in the SMS."

# Every lure the engine knows: (id, severity, template). The wording is English and region-free; the packs only add
# patterns, in any language, under these ids. Every pattern runs on every message, since SMS mix scripts and a
# message can come from anywhere.
KINDS = [
    ("sms.delivery_otp", Severity.CAUTION,
     "It asks you to give an OTP to the delivery agent ('{match}'). That is normal only in person, with the parcel in "
     "your hand; never give it on a call or through a link."),
    ("sms.asks_otp", Severity.DANGER,
     "It asks you to '{match}'. No bank, courier or government office ever asks for this."),
    ("sms.remote_app", Severity.DANGER,
     "It mentions '{match}', a screen-sharing app. Scammers use these to watch you type your PIN."),
    ("sms.install_app", Severity.CAUTION,
     "It says '{match}'. Install apps only from the Play Store, never from a message link."),
    ("sms.kyc", Severity.CAUTION, "It pushes a KYC, PAN or Aadhaar update ('{match}')." + CHECK),
    ("sms.disconnection", Severity.CAUTION, "It threatens a power cut ('{match}')." + CHECK),
    ("sms.echallan", Severity.CAUTION, "It talks about a traffic fine ('{match}')." + CHECK),
    ("sms.account_blocked", Severity.CAUTION,
     "It says '{match}', which pushes you to act without thinking." + CHECK),
    ("sms.reward", Severity.CAUTION,
     "It offers '{match}'. Free money that needs you to click or pay first is the bait." + CHECK),
    ("sms.toll", Severity.CAUTION, "It says you owe a toll ('{match}')." + CHECK),
    ("sms.parcel_fee", Severity.CAUTION,
     "It says a parcel is held, returned or needs a fee or an address check ('{match}')." + CHECK),
    ("sms.tax_refund", Severity.CAUTION,
     "It talks about a tax refund or tax problem ('{match}'). Tax offices do not send refunds through a link in a "
     "text." + CHECK),
    ("sms.new_number", Severity.CAUTION,
     "It says '{match}'. Before you send money or a code, call the number you already have for that person."),
    ("sms.sent_by_mistake", Severity.CAUTION,
     "It says money was sent to you by mistake ('{match}'). Return it only with your bank app's own return option, "
     "never to a new account or key they give you."),
    ("sms.job_offer", Severity.CAUTION,
     "It offers easy work or pay ('{match}'). Honest employers do not hire by surprise text or ask you to pay to "
     "work."),
]

# When the first rule fires, the second is dropped: it is the same request, read the safe way.
REPLACES = {"sms.delivery_otp": "sms.asks_otp"}
SENTENCE_END = re.compile(r"[.!?।]+(?=\s|$)")  # "Rs.500" and "Customer.Your" are not sentence ends

LANG_RES = [(lang, re.compile(p, re.I)) for lang, p in gather("LANGS")] + [("en", re.compile(""))]
NEGATION_RES = [(re.compile(p, re.I), side) for p, side in gather("NEGATIONS")]


def _sentences(text):
    """(start, end) of each sentence, so a lure never spans a sentence end."""
    ends = [m.end() for m in SENTENCE_END.finditer(text)]
    starts = [0] + ends
    return [(a, b) for a, b in zip(starts, ends + [len(text)]) if a < b]


def _negated(text, m, next_end):
    """before: just ahead of the lure. after: the lure and a few words on (Hindi and Tamil negate after the verb).
    next: from the lure to the end of the next sentence."""
    windows = {"before": text[max(0, m.start() - 40):m.start()], "after": text[m.start():m.end() + 20],
               "next": text[m.start():next_end]}
    return any(regex.search(windows[side]) for regex, side in NEGATION_RES)


def _lure(patterns):
    regex = re.compile("|".join(f"(?:{p})" for p in patterns), re.I)

    def predicate(ctx):
        text, spans = ctx["text"], _sentences(ctx["text"])
        for i, (start, end) in enumerate(spans):
            next_end = spans[min(i + 1, len(spans) - 1)][1]
            for m in regex.finditer(text, start, end):
                if not _negated(text, m, next_end):
                    return {"match": m.group(0), "lang": ctx["lang"]}
        return None
    return predicate


def _patterns():
    by_id = {rule_id: [] for rule_id, _, _ in KINDS}
    for rule_id, by_lang in gather("LURES"):
        by_id[rule_id].extend(by_lang.values())  # KeyError: a pack used an id that KINDS does not define
    return by_id


PATTERNS = _patterns()
RULES = [(rule_id, severity, _lure(PATTERNS[rule_id]), template)
         for rule_id, severity, template in KINDS if PATTERNS[rule_id]]


COMBO = [
    ("sms.lure_with_link", Severity.DANGER,
     lambda c: {"url": c["unofficial"][0], "lures": c["lures"], "lang": c["lang"]}
     if c["lures"] and c["unofficial"] else None,
     "It pressures you and then sends you to {url}, which is not an official site. This is the usual phishing pattern."),
]


# The patterns above are rules someone wrote; this is what real reported scams have in common.
READS = [
    ("sms.reads_like_scam", Severity.CAUTION, lambda c: {**c["reads"], "lang": "en"} if c["reads"] and not c["reads"]["sure"] else None,
     "It is worded like scam texts that people have reported ({words}). Don't use the link or number in it."),
    ("sms.reads_very_like_scam", Severity.DANGER, lambda c: {**c["reads"], "lang": "en"} if c["reads"] and c["reads"]["sure"] else None,
     "It is worded almost exactly like scam texts that people have reported ({words}). Don't use the link or number in it."),
]
# "Enter OTP 4512 to log in" brings you a code. "Send us the OTP" takes one from you.
BRINGS_CODE = re.compile(r"\b(?:otp|code|password)\b\W*(?:\w+\W+){0,8}?(?:is\b)?\W*\d{4,8}\b|\b\d{4,8}\b\W+(?:\w+\W+){0,3}?(?:otp|code|password)\b", re.I)
TAKES_CODE = re.compile(r"\b(?:reply|forward|send|tell|call|whatsapp|share (?:it |this |the )?(?:\w+ )?(?:with (?:us|me|our)|to))\b", re.I)


def detect_lang(text):
    return next(lang for lang, regex in LANG_RES if regex.search(text))


def analyze_text(text):
    text = links.clean(text)
    payments = [u.rstrip(".,;:!?)]") for u in upi.URI_RE.findall(text)]
    text = upi.URI_RE.sub(" ", text)
    words = links.URL_RE.sub(" ", text)  # lures are read from the words, not from inside links
    lang = detect_lang(words)
    facts = run_rules(RULES, {"text": words, "lang": lang})
    fired = {f.id for f in facts}
    facts = [f for f in facts if not any(REPLACES.get(r) == f.id for r in fired)]
    if BRINGS_CODE.search(words) and not links.find_urls(text) and not TAKES_CODE.search(re.sub(r"(?i)\b(?:do not|don't|never|not to)\b(?:\W+\w+){0,2}", "", words)):
        facts = [f for f in facts if f.id != "sms.asks_otp"]
    link_facts = links.analyze_text(text)
    official = {f.evidence["url"] for f in link_facts if f.id == "link.official"}
    unofficial = [u for u in links.find_urls(text) if u not in official]
    return (facts + run_rules(READS, {"reads": reads.level(text[:5000])}) + run_rules(COMBO, {"lures": [f.id for f in facts], "unofficial": unofficial, "lang": lang}) + link_facts
            + [f for u in payments for f in upi.analyze_uri(u)])
