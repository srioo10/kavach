"""English lures and links that are not tied to one country. Sources for the wording: docs/packs/us.md and gb.md."""

# Before a lure ("do not share OTP"), or a warning in the same or next sentence that points back at the thing just
# asked for ("Enter the OTP on the payment page. Do not share it with anyone."). "next" needs "it/this" so it cannot
# hide a different lure.
NEGATIONS = [
    # Not "do not delay, share your OTP" or "don't forget to share it": there the "not" belongs to something else.
    (r"\b(not|never|don'?t|do not|no one|nobody)\b(?:, (?:ever|under any circumstances),)?"
     r"(?!\W+(?:delay|wait|ignore|hesitate|worry|panic|miss|forget|fail|be)\b)[^.!?,\n]{0,25}$", "before"),
    (r"\bnever (?:ask|call|text|email|contact)\b[^.!?\n]{0,35}$", "before"),
    (r"\b(do not|don'?t|never)\s+(share|disclose|tell|give|forward)\s+(it|this|them)\b", "next"),
]

# A delivery OTP asked for on a call, by phone or through a link is the scam, not the doorstep handover.
# NO_CALL sits after the first word and looks at most 300 characters on, or long texts take minutes.
NO_CALL = r"(?![^.!?।\n]{0,300}\b(?:call|phone|whatsapp|link)\b)"
DELIVERY_PERSON = r"(?:delivery (?:agent|boy|executive|partner|person)|courier (?:boy|agent)|at (?:the|your) door(?:step)?)"
GAP = r"\W+(?:\w+\W+){0,%d}?"

LURES = {
    "sms.delivery_otp": {
        "en": r"\b(otp)" + NO_CALL + r"\b[^.!?\n]{0,60}?(?:\b" + DELIVERY_PERSON
              + r"|\b(?:at the time of|on|upon) delivery|\bdelivery ke (?:samay|time))\b"
              r"|\b" + DELIVERY_PERSON + NO_CALL + r"\b[^.!?\n]{0,60}?\botp\b",
    },
    "sms.asks_otp": {
        "en": r"\b(share|send|tell|give|provide|forward|reply(?: with)?|enter|update)\b" + GAP % 4
              + r"(otp|m?pin|cvv|password|one time password|(?:verification|security) code)\b",
    },
    "sms.remote_app": {"en": r"\b(anydesk|teamviewer|quick ?support|rustdesk|airdroid)\b"},
    "sms.install_app": {"en": r"\b(install|download)\b" + GAP % 4 + r"(app|apk|application)\b"},
    "sms.account_blocked": {
        "en": r"\b(account|a/c|card|sim|net ?banking)\b" + GAP % 4
              + r"(blocked|suspended|deactivated|frozen|locked|closed|on hold|restricted)\b"
              # FTC: texts "say they've noticed some suspicious activity on your account"
              r"|\bsuspicious (?:activity|login|sign-in|transaction|charge|purchase)\b",
    },
    "sms.reward": {"en": r"\b(reward points?|cashback|lottery|you have won|prize|free gift card)\b"},
    # USPS/FTC and Royal Mail quotes: a parcel held, returned or waiting on a fee or an address fix
    "sms.parcel_fee": {
        "en": r"\b(package|parcel|item|shipment)\b" + GAP % 8
              + r"(could not be delivered|undeliverable|on hold|held|suspended"
              r"|(?:returned|sent back) to (?:our|the) (?:\w+ )?(?:facility|depot|warehouse|office))\b"
              r"|\b(package|parcel)\b" + GAP % 6 + r"(pending|awaiting)\b"
              r"|\b(?:redelivery|re-delivery|customs) (?:fee|duty|charge|payment)\b"
              r"|\b(?:pay|unpaid|outstanding)\b[^.!?\n]{0,30}?\b(?:delivery|shipping|postage) (?:fee|charge)s?\b"
              r"|\b(?:incomplete (?:delivery )?address|address (?:provided )?was incomplete"
              r"|(?:update|confirm) your (?:full )?(?:delivery )?address|claim ownership)\b",
    },
    # IRS and HMRC: neither sends refund news by text
    "sms.tax_refund": {
        "en": r"\b(tax|irs|hmrc)\b" + GAP % 4 + r"(refund|rebate)\b|\b(stimulus payment|tax credit)s?\b",
    },
}

OFFICIAL = {"play.google.com": "Google Play Store", "apps.apple.com": "Apple App Store"}
