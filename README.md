# Kavach

Kavach reads an SMS, a link or a UPI QR code and tells you if it's a scam, with one plain sentence per reason. It runs
fully on your device: a set of rules for seven languages, plus a small model that learned what real scam texts sound
like. The model is 146 KB of plain Python, so the same engine works in the terminal and offline in the browser.

Tested on messages it had never seen:

| | Warned | Called danger |
|---|---|---|
| 948 scam texts that people reported | 63% | 47% |
| 2,706 texts from a real Indian inbox (bank alerts, OTPs, deliveries, chats) | 1.3% | 0.3% |
| 489 ordinary chats | 0.2% | 0% |

## Install

Needs Python 3.12 or newer.

```
git clone https://github.com/srioo10/kavach.git
cd kavach
python -m venv .venv && . .venv/bin/activate
pip install .
```

## Try it

```
kavach "Dear SBI user, your YONO account will be blocked today. Update your PAN card immediately: http://sbi-yono-kyc.in/update"
```

```
Verdict: DANGER
  [danger] It pressures you and then sends you to http://sbi-yono-kyc.in/update, which is not an official site. This is the usual phishing pattern.
  [caution] It pushes a KYC, PAN or Aadhaar update ('Update your PAN'). Check it in the official app or website, not via the link or number in the SMS.
  [caution] It says 'account will be blocked', which pushes you to act without thinking. Check it in the official app or website, not via the link or number in the SMS.
  [caution] sbi-yono-kyc.in uses the name 'sbi' but is not on our list of that company's real websites.
```

`kavach qr.png` reads a QR code from an image and checks that instead.

The web app is the same engine in the browser. Run `cd web && python -m http.server`, open http://localhost:8000,
then paste a message or pick a photo of a QR code. On Android you can install it from Chrome and share an SMS
straight to it. `web/kavach` is a symlink to the engine folder, not a copy.

The `pages` workflow publishes `web/` to GitHub Pages. It only runs while the repository is public, because Pages
is not available for this private repository on the free plan.

## What it checks

- **Messages.** Requests for an OTP or PIN, screen-sharing apps, "install this app", KYC or PAN updates, power
  cuts, traffic fines, blocked accounts, prizes, held parcels, tax refunds, unpaid tolls, "new number" texts, money
  "sent by mistake" and job offers. A "do not share your OTP" warning is not counted as a request.
- **Wording.** A word model trained on reported scam texts catches the ones no rule describes, and shows you the words
  that gave it away. English only.
- **Links.** Short-link services, `.apk` downloads, bare IP addresses, punycode hosts, and sites that imitate a
  known bank, courier or government domain (a near-miss spelling, the real name as a subdomain, or the brand name on
  another domain).
- **UPI QR codes and `upi://` links.** A fixed amount (scanning a QR sends money, it never receives it), no payee
  name, a payee name that sounds like a bank or refund office, a currency other than INR, and whether a merchant code
  is present.

Region knowledge lives in data-only packs in `kavach/packs/`. All packs run on every message, because a message can
come from anywhere.

| Pack | Languages | Official sites it knows |
|---|---|---|
| `intl` | English | Google Play, Apple App Store |
| `in` (India) | English, Hindi, Hinglish, Tamil | Indian banks, gov.in sites, Paytm, PhonePe |
| `us` | English | USPS, IRS, toll agencies, large US banks, PayPal |
| `gb` | English | GOV.UK, Royal Mail, Parcelforce, Evri, DPD, UK banks |
| `br` (Brazil) | Portuguese | gov.br, Correios, large Brazilian banks, Nubank |
| `es` (Spain, some Latin America) | Spanish | Correos, DGT, Agencia Tributaria, Spanish banks, SAT (Mexico) |

The sources for the non-India packs are in `docs/packs/`. The design is in [DESIGN.md](DESIGN.md).

## How verdicts work

Each check is one row in a table: an id, a severity, a test and a sentence. A check that fires produces a fact,
for example `upi.scan_to_pay` with severity `danger`, the exact values that triggered it, and the sentence shown to
the user. The verdict is the worst severity among the facts: `info`, `caution` or `danger`. One combination is
promoted: any message lure plus a link to a site that is not on the official list is `danger`.

From Python, `kavach.analyze(text_or_image_path)` returns `Verdict(level, facts)`.

## What it does not do

- It does not check APK files. See [below](#apk-checking).
- It does not open links, look anything up online, run code or use a language model. It only reads the text.
- A clean verdict means no known sign was found. It does not mean the message is safe.
- Messages in Telugu, Bengali, French, German, Tamil in Latin script and other languages are not matched. Verdict
  sentences are English only.
- Official site lists are short and kept by hand. A real bank missing from the list gets a `caution` if its name
  contains a known brand.
- A shop's own checkout QR with a fixed amount is also called `danger`, because the tool cannot tell who showed you
  the QR.

## How it was measured

`tools/train.py` trains the word model and prints the table at the top. The scams come from
[scam-shield-sms](https://huggingface.co/datasets/rasheq/scam-shield-sms) (CC BY 4.0), which builds on the reports collected by
[Agarwal et al., IMC 2025](https://doi.org/10.1145/3730567.3764431) and [Nahapetyan et al., IEEE S&P 2024](https://github.com/wspr-ncsu/sms-phishing).
The inbox is a [public sample](https://huggingface.co/datasets/gandharvbakshi/SMS-dataset-sample-10k) of one person's. Texts that share
a template with the training part were kept out of the test. Rules alone caught 24% and called 1.2% of the inbox dangerous. Some
"missed" scams are real bank texts that people reported anyway.

## APK checking

APK triage was tested twice and failed both times, so it is not in the tool.

- [v1](killtest/RESULT.md) ([plan](killtest/PREREG.md)): five static rules for Indian SMS-stealer APKs flagged 0
  of 3 stealers. All the samples were droppers, and the stealer was a hidden second stage.
- [v2](killtest/RESULT_v2.md) ([plan](killtest/PREREG_v2.md)): rules aimed at droppers flagged 4 of 6 malicious
  APKs (the bar was 5) and also flagged the F-Droid client (the bar was 0 false alarms).

Both rule sets were written down before the samples were downloaded.

## Privacy

Everything runs on your device. The web app runs the Python engine in the browser through Pyodide, so nothing you
paste or pick is uploaded. After the first visit it also works offline.

## Development

```
pip install -e '.[test]'
python -m pytest
```

CI runs the tests on every push.

## Status

Version 1.1.0. The message, link and UPI checks are done and tested. APK checking is not planned after the two
failed tests above. See [CHANGELOG.md](CHANGELOG.md).

## Licence

MIT, see [LICENSE](LICENSE). `web/vendor/jsQR.js` is Apache-2.0, see `web/vendor/jsQR.LICENSE`.
