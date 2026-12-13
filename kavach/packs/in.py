"""India: English, Hindi (Devanagari), Hinglish and Tamil lures; UPI; .bank.in / gov.in sites."""

# Script decides Tamil and Hindi; Latin text with Hindi function words is Hinglish.
LANGS = [
    ("ta", r"[஀-௿]"),
    ("hi", r"[ऀ-ॿ]"),
    ("hi-latn", r"\b(hai|hain|aap|aapka|aapke|aapki|apna|apne|karein|karen|karo|kijiye|jayega|jaega|hoga|nahi|kripya|"
                r"turant|batao|bataein|batayein|batayiye|bhejo|bhejiye|bhejein|kisi|warna|jaldi)\b"),
]

# "after": the lure and the few words after it, since Hindi and Tamil put the negation after the verb
# ("share na karein", "பகிர வேண்டாம்"). "nahi" and "இல்லை" are left out on purpose: "KYC update nahi hua" is the lure.
NEGATIONS = [
    (r"\b(na|mat)\s+(kar|bata|bhej|de|di|share)\w*", "after"),
    (r"(?<!\S)(न|ना|मत)\s+(कर|बता|दे|दी|भेज|शेयर|साझा)", "after"),
    (r"வேண்டாம்|கூடாது|ாதீர்கள்", "after"),
]

# Indic patterns use no \b: Python counts Devanagari and Tamil vowel signs as non-word characters.
IN = r"[^।.!?\n]{0,40}?"  # up to a sentence's worth of words between noun and verb
# after the first word, never in front (see intl.py)
NO_CALL = r"(?![^.!?।\n]{0,300}(?:कॉल|फोन|फ़ोन|लिंक|\b(?:call|phone|link)\b))"
DELIVERY_HI = r"(डिलीवरी|डिलिवरी) ?(एजेंट|बॉय|पार्टनर|वाले|कर्मचारी)"
DELIVERY_TA = r"(டெலிவரி) ?(ஏஜென்ட்|நபர்|பணியாளர்)"

LURES = {
    "sms.delivery_otp": {
        "hi": DELIVERY_HI + NO_CALL + IN + r"(ओटीपी|otp)|(ओटीपी|otp)" + NO_CALL + IN + DELIVERY_HI,
        "ta": DELIVERY_TA + IN + r"(ஓடிபி|otp)|(ஓடிபி|otp)" + IN + DELIVERY_TA,
    },
    "sms.asks_otp": {
        "hi-latn": r"\b(otp|m?pin|cvv|password)\b\W+(?:\w+\W+){0,5}?(batao|bata do|bataiye|batayiye|batayein|batayen|"
                   r"bataein|bataen|batain|bataye|bata dijiye|bata dein|bhejo|bhej do|bhejiye|bhejein|bhejen|bhej dein|"
                   r"share kar\w*|share kijiye|de do|de dein|dijiye)\b"
                   r"|\b(batao|bataiye|batayiye|bataein|batayein|bhejo|bhejiye|share karo)\b\W+(?:\w+\W+){0,3}?(otp|m?pin|cvv)\b",
        "hi": r"(otp|ओटीपी|पिन|सीवीवी|पासवर्ड)" + IN + r"(बताएं|बताएँ|बताइए|बताओ|बता दें|बता दो|भेजें|भेजो|भेजिए|"
              r"शेयर कर|साझा कर|दीजिए|दे दो|दें)",
        "ta": r"(otp|ஓடிபி|cvv|கடவுச்சொல்)" + IN + r"(சொல்லுங்கள்|சொல்லவும்|கூறுங்கள்|அனுப்பு|பகிர|"
              r"தெரிவிக்க|கொடுங்கள்)",
    },
    "sms.remote_app": {
        "hi": r"एनी ?डेस्क|टीम ?व्यूअर",
        "ta": r"எனி ?டெஸ்க்|டீம் ?வியூவர்",
    },
    "sms.install_app": {
        "hi-latn": r"\b(app|apk|application)\b\W+(?:\w+\W+){0,4}?(download|install)\s+(kar|kij)\w*",
        "hi": r"(ऐप|एप|एपीके|app|apk)" + IN + r"(डाउनलोड|इंस्टॉल|इंस्टाल)",
        "ta": r"(செயலி|ஆப்|app|apk)" + IN + r"(பதிவிறக்க|நிறுவ|டவுன்லோட்|இன்ஸ்டால்)",
    },
    "sms.kyc": {
        "en": r"\b(kyc|pan|aadhaa?r)\b\W+(?:\w+\W+){0,5}?(expir\w*|pending|update\w*|suspend\w*|block\w*|incomplete)"
              r"|\b(update|verify|link)\b\W+(?:\w+\W+){0,3}?(kyc|pan|aadhaa?r)\b",
        "hi-latn": r"\b(kyc|pan|aadhaa?r)\b\W+(?:\w+\W+){0,5}?(adhura|adhoora|band|khatam|samapt|karwa\w*|karaa?\w*)\b",
        "hi": r"(केवाईसी|kyc|पैन|आधार)" + IN + r"(अपडेट|अधूरा|अधूरी|लंबित|समाप्त|बंद|ब्लॉक|सत्यापन|वेरीफाई)",
        "ta": r"(கேஒய்சி|kyc|பான்|ஆதார்)" + IN + r"(புதுப்பி|அப்டேட்|நிலுவை|காலாவதி|முடக்க|நிறுத்த)",
    },
    "sms.disconnection": {
        "en": r"\b(electricity|power|bijli|connection)\b\W+(?:\w+\W+){0,6}?(disconnect\w*|cut)\b",
        "hi-latn": r"\b(bijli|bijlee|light|electricity|connection|meter)\b\W+(?:\w+\W+){0,6}?(kat|kaat|katega|kategi|"
                   r"band)\b",
        "hi": r"(बिजली|कनेक्शन|लाइट)" + IN + r"(कट|काट|बंद)",
        # no bare "கட்": it is the start of "கட்டணம்" (bill)
        "ta": r"(மின் இணைப்பு|மின்சார|மின்வாரிய|கரண்ட்)" + IN + r"(துண்டிக்க|துண்டிப்பு|நிறுத்தப்படும்|கட் ஆகும்|கட் செய்ய)",
    },
    "sms.echallan": {
        "en": r"\b(e-?challan|traffic challan|traffic (?:fine|violation))\b",
        "hi-latn": r"\bchallan\b\W+(?:\w+\W+){0,4}?(pending|bhar\w*|jama|baki|baaki|jurmana)\b",
        "hi": r"ई-?चालान|(?:ट्रैफिक|यातायात) चालान|चालान" + IN + r"(बकाया|लंबित|भरें|जुर्माना)",
        "ta": r"இ-?சலான்|போக்குவரத்து அபராதம்|சலான்" + IN + r"(நிலுவை|செலுத்த)",
    },
    "sms.account_blocked": {
        "hi-latn": r"\b(account|khata|khaata|a/c|card|sim)\b\W+(?:\w+\W+){0,4}?(band|bandh|block|blocked|freeze|suspend)\b",
        "hi": r"(खाता|अकाउंट|कार्ड|सिम)" + IN + r"(बंद|ब्लॉक|निलंबित|फ्रीज)",
        "ta": r"(கணக்கு|அக்கவுண்ட்|கார்டு|சிம்)" + IN + r"(முடக்க|தடை|பிளாக்|நிறுத்த)",
    },
    "sms.reward": {
        "en": r"\bkbc\b",
        "hi-latn": r"\b(inaam|inam|jeeta|jeete|jeeti|jeet gaye)\b",
        "hi": r"इनाम|ईनाम|रिवॉर्ड|रिवार्ड|कैशबैक|लॉटरी|जीता|जीते|पुरस्कार",
        "ta": r"பரிசு|வெகுமதி|ரிவார்டு|கேஷ்பேக்|லாட்டரி|வென்றுள்ளீர்கள்|வென்றீர்கள்",
    },
}

# shortcut: hand-kept list of real Indian bank/gov/payment sites; upgrade to a maintained list before launch.
OFFICIAL = {
    "sbi.co.in": "SBI", "onlinesbi.sbi": "SBI", "sbi.bank.in": "SBI", "sbicard.com": "SBI Card",
    "hdfcbank.com": "HDFC Bank", "hdfc.bank.in": "HDFC Bank", "icicibank.com": "ICICI Bank",
    "icici.bank.in": "ICICI Bank", "axisbank.com": "Axis Bank", "kotak.com": "Kotak Mahindra Bank",
    "parivahan.gov.in": "Parivahan (e-challan)", "incometax.gov.in": "Income Tax Department",
    "uidai.gov.in": "UIDAI (Aadhaar)", "npci.org.in": "NPCI", "indiapost.gov.in": "India Post",
    "rbi.org.in": "RBI", "paytm.com": "Paytm", "phonepe.com": "PhonePe",
}
BRANDS = ["sbi", "hdfc", "icici", "axis", "kotak", "parivahan", "echallan", "incometax", "uidai",
          "aadhaar", "npci", "indiapost", "rbi", "paytm", "phonepe"]
SUFFIXES = {"co.in", "gov.in", "org.in", "net.in", "ac.in", "nic.in", "bank.in"}
TLDS = ["in", "sbi", "bank"]

# UPI payee names that pretend to be an office ("Electricity Board Refund"); read by kavach/upi.py.
UPI_OFFICIAL_WORDS = (r"\b(bank|refund|customer\s*care|kyc|govt|government|police|income\s*tax|electricity|"
                      r"cashback|reward|lottery|rbi|npci|sbi|hdfc|icici)\b")
