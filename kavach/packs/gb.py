"""United Kingdom: "Hi Mum" new-number texts, Royal Mail, HMRC, UK banks. Sources: docs/packs/gb.md.
Royal Mail parcel and HMRC refund wording is in intl.py, shared with other English countries."""

LURES = {
    # PSNI quotes: "Mum I've changed number from provider this is my new number", "Hey mum, it's me..."
    "sms.new_number": {
        "en": r"\b(mum|mom|mam|mummy|dad|daddy)\b[^.!?\n]{0,60}?\b(new number|changed (?:my )?number|lost my phone"
              r"|(?:broke|dropped) my phone|phone (?:is |got )?(?:broken|lost|damaged))\b"
              r"|\b(this is my new number|i'?ve changed (?:my )?number)\b",
    },
}

# Checked Dec 12 2026: each resolves to the brand's own site (royalmail.com and parcelforce.com answer 403 to
# scripts). gov.uk covers hmrc.gov.uk, dvla and every other central government site.
OFFICIAL = {
    "gov.uk": "UK government (GOV.UK)", "royalmail.com": "Royal Mail", "parcelforce.com": "Parcelforce",
    "evri.com": "Evri", "dpd.co.uk": "DPD", "barclays.co.uk": "Barclays", "barclays.com": "Barclays",
    "hsbc.co.uk": "HSBC UK", "lloydsbank.com": "Lloyds Bank", "natwest.com": "NatWest",
    "santander.co.uk": "Santander UK", "santander.com": "Santander",
}
BRANDS = ["hmrc", "royalmail", "parcelforce", "evri", "dvla", "barclays", "hsbc", "lloyds", "natwest", "santander"]
SUFFIXES = {"co.uk", "gov.uk", "org.uk", "ac.uk"}
TLDS = ["uk"]
