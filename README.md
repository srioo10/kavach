# Kavach

Kavach checks a UPI QR code, a `upi://` payment link or an SMS for the usual signs of a scam and prints a
verdict (`info`, `caution` or `danger`) with one plain sentence per reason. It runs offline: no network
calls, no LLM, nothing is executed. The design is in [DESIGN.md](DESIGN.md); this is step 1 of it.

## Use it

Open the web app at https://srioo10.github.io/kavach/ (live once GitHub Pages is switched on for this repo). Paste a
message, a link or the text of a UPI QR code and press Check, or pick a screenshot or photo of a QR code. The
verdict comes with one sentence per reason.

The check runs on your phone or computer. The Python engine below runs inside the browser through Pyodide, so
nothing you paste or pick is sent anywhere. After the first visit it also works offline.

- **Android:** open the page in Chrome and choose "Install app" (or "Add to Home screen"). Kavach then shows up in
  the share menu, so you can share a suspicious SMS or link straight to it and the check runs at once.
- **iPhone and laptops:** copy the message and paste it into the page. iOS does not let web apps receive shares.

To run the web app locally: `cd web && python -m http.server`, then open http://localhost:8000. `web/kavach` is a
symlink to the engine folder, not a copy.

## Use from Python

```
pip install -e '.[test]'
python -m kavach "<sms text or upi:// link>"
python -m kavach qr.png
python -m pytest
```

From Python, `kavach.analyze(text_or_image_path)` returns a `Verdict(level, facts)`. Each `Fact` has a stable `id`
(such as `upi.scan_to_pay`), a severity, the exact values that triggered it in `evidence`, and the sentence.

## Example output

These are real runs.

```
$ python -m kavach "Dear SBI user, your YONO account will be blocked today. Update your PAN card immediately: http://sbi-yono-kyc.in/update"
Verdict: DANGER
  [danger] It pressures you and then sends you to http://sbi-yono-kyc.in/update, which is not an official site. This is the usual phishing pattern.
  [caution] It pushes a KYC, PAN or Aadhaar update ('Update your PAN'). Check it in the official app or website, not via the link or number in the SMS.
  [caution] It says 'account will be blocked', which pushes you to act without thinking. Check it in the official app or website, not via the link or number in the SMS.
  [caution] sbi-yono-kyc.in uses the name 'sbi' but is not on our list of that company's real websites.

$ python -m kavach qr.png        # QR for upi://pay?pa=cashback.offer@ybl&pn=PhonePe%20Cashback&am=4999&cu=INR
Verdict: DANGER
  [danger] Scanning this QR SENDS ₹4,999 to cashback.offer@ybl (name: PhonePe Cashback). You never scan a QR to receive money.
  [caution] The payee calls itself 'PhonePe Cashback', but the money goes to the UPI ID cashback.offer@ybl. Banks and government offices do not send refunds or rewards by QR.
  [info] cashback.offer@ybl has no merchant code, so it is most likely a personal account, not a registered shop.

$ python -m kavach "482913 is your OTP for txn of Rs.1,250.00 at AMAZON on HDFC Bank card XX1234. Do not share OTP with anyone. -HDFC Bank"
Verdict: INFO
  No warning signs found. This does not prove it is safe.
```

## What it checks

- **UPI** (`kavach/upi.py`): a fixed amount (the QR sends money; it never receives it), a missing payee name, a payee
  name that sounds like a bank, refund or reward, a currency other than INR, a broken URI or amount, and whether a
  merchant code is present.
- **Links** (`kavach/links.py`): short-link services, `.apk` downloads, bare IP addresses, punycode hosts, and
  hosts that imitate a short list of real bank and government domains (near-miss spelling, the real domain used as
  a subdomain, or the brand name on another domain).
- **SMS** (`kavach/sms.py`): requests for an OTP or PIN (an OTP for the delivery agent at the door is only a `caution`), screen-sharing apps, "install this app", KYC/PAN updates,
  power disconnection, e-challans, blocked accounts and reward points, in English, Hindi (Devanagari), Hinglish and
  Tamil. Each lure has one pattern per language, and "do not share your OTP" style warnings in all four are not
  counted. The fact's `evidence` carries the detected language (`en`, `hi`, `hi-latn` or `ta`); the sentences are
  still English. Any lure plus a link to a site not on the official list makes the verdict `danger`.

Region knowledge lives in data-only packs in `kavach/packs/`, and all of them run on every message, since a
message can come from anywhere:

| Pack | Languages | Lures | Official sites |
|---|---|---|---|
| `intl` | English | OTP/PIN/verification-code requests, screen-sharing apps, install-this-app, blocked account or "suspicious activity", prizes, parcel held or fee due, tax refund | Google Play, Apple App Store |
| `in` (India) | English, Hindi, Hinglish, Tamil | the above plus KYC/PAN/Aadhaar, power cut, e-challan; UPI payee words | Indian banks, gov.in sites, Paytm, PhonePe |
| `us` | English | unpaid tolls (E-ZPass, SunPass, FasTrak), fake job offers | USPS, IRS, toll agencies, big US banks, PayPal |
| `gb` | English | "Hi Mum, this is my new number" | GOV.UK, Royal Mail, Parcelforce, Evri, DPD, UK banks |
| `br` (Brazil) | Portuguese | Pix sent by mistake, taxed parcel, fake bank call centre, WhatsApp code theft, CPF/refund | gov.br, Correios, big Brazilian banks, Nubank |
| `es` (Spain, some Latin America) | Spanish | Correos customs fee, DGT fine, tax refund, "Hola mamá" new number, card blocked | Correos, DGT, Agencia Tributaria, Spanish banks, SAT (Mexico), Correos de Chile |

The sources behind each new pack are listed in `docs/packs/`. Each analyzer is one table of
`(id, severity, predicate, template)` rows. Adding a rule means adding a row; adding a country means adding a pack
file.

## Limits

- SMS lures are matched in English, Hindi, Hinglish, Tamil, Portuguese and Spanish only. Tamil written in Latin
  script, Telugu, Bengali, French, German and other languages are not matched. All patterns are hand-written from
  official scam warnings and common wording, not tested on a corpus of real messages, so spelling variants slip
  through. Verdict sentences are English only, whatever language the message is in.
- Outside India the packs only know the brands and lures listed above. A US or UK bank not on the list is not
  recognised as official, and a Brazilian "new number" message is not matched (no official source quoted it).
- The official domain lists are short and kept by hand. A real bank site missing from it gets a `caution` if its name
  contains a bank brand.
- A shop's own checkout QR with a fixed amount is also called `danger`: the tool cannot tell who showed you the QR.
- A clean verdict means no known sign was found, not that the message is safe. New wording slips through.
- No APK analysis yet (step 2 of DESIGN.md).
