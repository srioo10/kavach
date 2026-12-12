import re
import unicodedata

from kavach import links
from kavach.facts import Severity, run_rules

# First match wins. Script decides Tamil and Hindi; Latin text with Hindi function words is Hinglish.
LANGS = [
    ("ta", r"[஀-௿]"),
    ("hi", r"[ऀ-ॿ]"),
    ("hi-latn", r"\b(hai|hain|aap|aapka|aapke|aapki|apna|apne|karein|karen|karo|kijiye|jayega|jaega|hoga|nahi|kripya|"
                r"turant|batao|bataein|batayein|batayiye|bhejo|bhejiye|bhejein|kisi|warna|jaldi)\b"),
    ("en", r""),
]

# (pattern, side). "before": the text just before a lure ("do not share OTP"). "after": the lure and the few words
# after it, since Hindi and Tamil put the negation after the verb ("share na karein", "பகிர வேண்டாம்").
# "nahi" and "இல்லை" are left out on purpose: "KYC update nahi hua" is the lure, not a warning.
# "next": a warning in the same or the next sentence that points back at the thing just asked for ("Enter the OTP on
# the payment page. Do not share it with anyone."). It needs "it/this" so it cannot hide a different lure.
NEGATIONS = [
    (r"\b(not|never|don'?t|do not|no one|nobody)\b[^.!?\n]{0,25}$", "before"),
    (r"\b(do not|don'?t|never)\s+(share|disclose|tell|give|forward)\s+(it|this|them)\b", "next"),
    (r"\b(na|mat)\s+(kar|bata|bhej|de|di|share)\w*", "after"),
    (r"(?<!\S)(न|ना|मत)\s+(कर|बता|दे|दी|भेज|शेयर|साझा)", "after"),
    (r"வேண்டாம்|கூடாது|ாதீர்கள்", "after"),
]

# Indic patterns use no \b: Python counts Devanagari and Tamil vowel signs as non-word characters.
IN = r"[^।.!?\n]{0,40}?"  # up to a sentence's worth of words between noun and verb

# A delivery OTP asked for on a call, by phone or through a link is the scam, not the doorstep handover.
NO_CALL = r"(?![^.!?।\n]*(?:\b(?:call|phone|whatsapp|link)\b|कॉल|फोन|फ़ोन|लिंक))"

# (id, severity, {lang: pattern}, template). Every language's pattern runs on every message, since SMS mix
# scripts ("aapka OTP", "KYC अपडेट करें").
LURES = [
    # Giving a delivery OTP at the door is how many couriers work; on a call or through a link it is the scam.
    ("sms.delivery_otp", Severity.CAUTION, {
        "en": NO_CALL + r"\b(otp)\b[^.!?\n]{0,60}?\b(delivery (?:agent|boy|executive|partner|person)|courier (?:boy|agent)|"
              r"at (?:the|your) door(?:step)?|(?:at the time of|on|upon) delivery|delivery ke (?:samay|time))\b"
              r"|" + NO_CALL + r"\b(delivery (?:agent|boy|executive|partner|person)|at (?:the|your) door(?:step)?)\b[^.!?\n]{0,60}?\botp\b",
        "hi": NO_CALL + r"(डिलीवरी|डिलिवरी) ?(एजेंट|बॉय|पार्टनर|वाले|कर्मचारी)" + IN + r"(ओटीपी|otp)"
              r"|" + NO_CALL + r"(ओटीपी|otp)" + IN + r"(डिलीवरी|डिलिवरी) ?(एजेंट|बॉय|पार्टनर|वाले|कर्मचारी)",
        "ta": r"(டெலிவரி) ?(ஏஜென்ட்|நபர்|பணியாளர்)" + IN + r"(ஓடிபி|otp)|(ஓடிபி|otp)" + IN + r"(டெலிவரி) ?(ஏஜென்ட்|நபர்|பணியாளர்)",
    }, "It asks you to give an OTP to the delivery agent ('{match}'). That is normal only in person, with the parcel in "
       "your hand; never give it on a call or through a link."),
    ("sms.asks_otp", Severity.DANGER, {
        "en": r"\b(share|send|tell|give|provide|forward|reply(?: with)?|enter|update)\b\W+(?:\w+\W+){0,4}?"
              r"(otp|m?pin|cvv|password|one time password)\b",
        "hi-latn": r"\b(otp|m?pin|cvv|password)\b\W+(?:\w+\W+){0,5}?(batao|bata do|bataiye|batayiye|batayein|batayen|"
                   r"bataein|bataen|batain|bataye|bata dijiye|bata dein|bhejo|bhej do|bhejiye|bhejein|bhejen|bhej dein|"
                   r"share kar\w*|share kijiye|de do|de dein|dijiye)\b"
                   r"|\b(batao|bataiye|batayiye|bataein|batayein|bhejo|bhejiye|share karo)\b\W+(?:\w+\W+){0,3}?(otp|m?pin|cvv)\b",
        "hi": r"(otp|ओटीपी|पिन|सीवीवी|पासवर्ड)" + IN + r"(बताएं|बताएँ|बताइए|बताओ|बता दें|बता दो|भेजें|भेजो|भेजिए|"
              r"शेयर कर|साझा कर|दीजिए|दे दो|दें)",
        "ta": r"(otp|ஓடிபி|cvv|கடவுச்சொல்)" + IN + r"(சொல்லுங்கள்|சொல்லவும்|கூறுங்கள்|அனுப்பு|பகிர|"
              r"தெரிவிக்க|கொடுங்கள்)",
    }, "It asks you to '{match}'. No bank, courier or government office ever asks for this."),
    ("sms.remote_app", Severity.DANGER, {
        "en": r"\b(anydesk|teamviewer|quick ?support|rustdesk|airdroid)\b",
        "hi": r"एनी ?डेस्क|टीम ?व्यूअर",
        "ta": r"எனி ?டெஸ்க்|டீம் ?வியூவர்",
    }, "It mentions '{match}', a screen-sharing app. Scammers use these to watch you type your PIN."),
    ("sms.install_app", Severity.CAUTION, {
        "en": r"\b(install|download)\b\W+(?:\w+\W+){0,4}?(app|apk|application)\b",
        "hi-latn": r"\b(app|apk|application)\b\W+(?:\w+\W+){0,4}?(download|install)\s+(kar|kij)\w*",
        "hi": r"(ऐप|एप|एपीके|app|apk)" + IN + r"(डाउनलोड|इंस्टॉल|इंस्टाल)",
        "ta": r"(செயலி|ஆப்|app|apk)" + IN + r"(பதிவிறக்க|நிறுவ|டவுன்லோட்|இன்ஸ்டால்)",
    }, "It says '{match}'. Install apps only from the Play Store, never from a message link."),
    ("sms.kyc", Severity.CAUTION, {
        "en": r"\b(kyc|pan|aadhaa?r)\b\W+(?:\w+\W+){0,5}?(expir\w*|pending|update\w*|suspend\w*|block\w*|incomplete)"
              r"|\b(update|verify|link)\b\W+(?:\w+\W+){0,3}?(kyc|pan|aadhaa?r)\b",
        "hi-latn": r"\b(kyc|pan|aadhaa?r)\b\W+(?:\w+\W+){0,5}?(adhura|adhoora|band|khatam|samapt|karwa\w*|karaa?\w*)\b",
        "hi": r"(केवाईसी|kyc|पैन|आधार)" + IN + r"(अपडेट|अधूरा|अधूरी|लंबित|समाप्त|बंद|ब्लॉक|सत्यापन|वेरीफाई)",
        "ta": r"(கேஒய்சி|kyc|பான்|ஆதார்)" + IN + r"(புதுப்பி|அப்டேட்|நிலுவை|காலாவதி|முடக்க|நிறுத்த)",
    }, "It pushes a KYC, PAN or Aadhaar update ('{match}')."
       " Check it in the official app or website, not via the link or number in the SMS."),
    ("sms.disconnection", Severity.CAUTION, {
        "en": r"\b(electricity|power|bijli|connection)\b\W+(?:\w+\W+){0,6}?(disconnect\w*|cut)\b",
        "hi-latn": r"\b(bijli|bijlee|light|electricity|connection|meter)\b\W+(?:\w+\W+){0,6}?(kat|kaat|katega|kategi|"
                   r"band)\b",
        "hi": r"(बिजली|कनेक्शन|लाइट)" + IN + r"(कट|काट|बंद)",
        # no bare "கட்": it is the start of "கட்டணம்" (bill)
        "ta": r"(மின் இணைப்பு|மின்சார|மின்வாரிய|கரண்ட்)" + IN + r"(துண்டிக்க|துண்டிப்பு|நிறுத்தப்படும்|கட் ஆகும்|கட் செய்ய)",
    }, "It threatens a power cut ('{match}')."
       " Check it in the official app or website, not via the link or number in the SMS."),
    ("sms.echallan", Severity.CAUTION, {
        "en": r"\b(e-?challan|traffic challan|traffic (?:fine|violation))\b",
        "hi-latn": r"\bchallan\b\W+(?:\w+\W+){0,4}?(pending|bhar\w*|jama|baki|baaki|jurmana)\b",
        "hi": r"ई-?चालान|(?:ट्रैफिक|यातायात) चालान|चालान" + IN + r"(बकाया|लंबित|भरें|जुर्माना)",
        "ta": r"இ-?சலான்|போக்குவரத்து அபராதம்|சலான்" + IN + r"(நிலுவை|செலுத்த)",
    }, "It talks about a traffic fine ('{match}')."
       " Check it in the official app or website, not via the link or number in the SMS."),
    ("sms.account_blocked", Severity.CAUTION, {
        "en": r"\b(account|a/c|card|sim|net ?banking)\b\W+(?:\w+\W+){0,4}?(blocked|suspended|deactivated|frozen|locked|"
              r"closed)\b",
        "hi-latn": r"\b(account|khata|khaata|a/c|card|sim)\b\W+(?:\w+\W+){0,4}?(band|bandh|block|blocked|freeze|suspend)\b",
        "hi": r"(खाता|अकाउंट|कार्ड|सिम)" + IN + r"(बंद|ब्लॉक|निलंबित|फ्रीज)",
        "ta": r"(கணக்கு|அக்கவுண்ட்|கார்டு|சிம்)" + IN + r"(முடக்க|தடை|பிளாக்|நிறுத்த)",
    }, "It says '{match}', which pushes you to act without thinking."
       " Check it in the official app or website, not via the link or number in the SMS."),
    ("sms.reward", Severity.CAUTION, {
        "en": r"\b(reward points?|cashback|lottery|you have won|kbc|prize)\b",
        "hi-latn": r"\b(inaam|inam|jeeta|jeete|jeeti|jeet gaye)\b",
        "hi": r"इनाम|ईनाम|रिवॉर्ड|रिवार्ड|कैशबैक|लॉटरी|जीता|जीते|पुरस्कार",
        "ta": r"பரிசு|வெகுமதி|ரிவார்டு|கேஷ்பேக்|லாட்டரி|வென்றுள்ளீர்கள்|வென்றீர்கள்",
    }, "It offers '{match}'. Free money that needs you to click or pay first is the bait."
       " Check it in the official app or website, not via the link or number in the SMS."),
]

# When the first rule fires, the second is dropped: it is the same request, read the safe way.
REPLACES = {"sms.delivery_otp": "sms.asks_otp"}
SENTENCE_END = re.compile(r"[.!?।]+(?=\s|$)")  # "Rs.500" and "Customer.Your" are not sentence ends

LANG_RES = [(lang, re.compile(p, re.I)) for lang, p in LANGS]
NEGATION_RES = [(re.compile(p, re.I), side) for p, side in NEGATIONS]


def _sentences(text):
    """(start, end) of each sentence, so a lure never spans a sentence end."""
    ends = [m.end() for m in SENTENCE_END.finditer(text)]
    starts = [0] + ends
    return [(a, b) for a, b in zip(starts, ends + [len(text)]) if a < b]


def _negated(text, m, next_end):
    windows = {"before": text[max(0, m.start() - 40):m.start()], "after": text[m.start():m.end() + 20],
               "next": text[m.start():next_end]}
    return any(regex.search(windows[side]) for regex, side in NEGATION_RES)


def _lure(patterns):
    regex = re.compile("|".join(f"(?:{p})" for p in patterns.values()), re.I)

    def predicate(ctx):
        text, spans = ctx["text"], _sentences(ctx["text"])
        for i, (start, end) in enumerate(spans):
            next_end = spans[min(i + 1, len(spans) - 1)][1]
            for m in regex.finditer(text, start, end):
                if not _negated(text, m, next_end):
                    return {"match": m.group(0), "lang": ctx["lang"]}
        return None
    return predicate


RULES = [(rule_id, severity, _lure(patterns), template) for rule_id, severity, patterns, template in LURES]


COMBO = [
    ("sms.lure_with_link", Severity.DANGER,
     lambda c: {"url": c["unofficial"][0], "lures": c["lures"], "lang": c["lang"]}
     if c["lures"] and c["unofficial"] else None,
     "It pressures you and then sends you to {url}, which is not an official site. This is the usual phishing pattern."),
]


def detect_lang(text):
    return next(lang for lang, regex in LANG_RES if regex.search(text))


def analyze_text(text):
    text = " ".join(unicodedata.normalize("NFC", text).split())
    words = links.URL_RE.sub(" ", text)  # lures are read from the words, not from inside links
    lang = detect_lang(words)
    facts = run_rules(RULES, {"text": words, "lang": lang})
    fired = {f.id for f in facts}
    facts = [f for f in facts if not any(REPLACES.get(r) == f.id for r in fired)]
    link_facts = links.analyze_text(text)
    official = {f.evidence["url"] for f in link_facts if f.id == "link.official"}
    unofficial = [u for u in links.find_urls(text) if u not in official]
    return facts + run_rules(COMBO, {"lures": [f.id for f in facts], "unofficial": unofficial, "lang": lang}) + link_facts
