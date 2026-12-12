# Fake payment screenshots: what is known (checked 2026-12-12)

Question: can Kavach look at a "payment successful" screenshot that a buyer, tenant or stranger sends and say it is
probably fake? This note covers how the fakes are made, what the payment companies and regulators tell people to
do, and which signals can be read from the image alone. Sources are listed at the end and numbered in the text.

## How the fakes are made

There are three routes, from cheapest to most work.

1. **Spoof apps.** Android apps such as "Spoof Paytm" copy the payment app's success screen and animation. The user
   types a name, number and amount and the app shows a green tick. Indian police have arrested people for this in
   Delhi (one man, over 200 shopkeepers, 2021) [1], Mumbai (Rs 49,400 at a restaurant, 2022) [2] and Chembur (three
   restaurants, 2023, app downloaded from the Play Store, with a matching fake SMS sent from a private number) [3].
   The same thing was reported in China for WeChat and Alipay in 2019, including fake "money received" voice
   alerts [4]. In this route the victim often sees the screen on the scammer's phone and never gets a file.
2. **Generator websites.** Free sites render a complete GPay, PhonePe, Paytm, PayPal, Cash App, Venmo or Apple Pay
   success screen in the browser and export it as PNG, JPG or PDF. They let you set the amount, names, bank, status,
   date and the UTR or transaction ID; one has a button that "generates realistic Transaction IDs and UTR numbers",
   another adds a phone frame and optional EXIF metadata [5][6][7][8]. Most carry a "for design or education only"
   disclaimer. Their sample screens show a status-bar clock of 9:41 or 09:41 [6][8], the time Apple uses in its
   marketing images.
3. **Editing a real screenshot.** The forger takes a genuine screenshot (their own, or one sent by someone else) and
   changes the amount, name or date in an image editor. PhonePe's guidance says fakes are made "by editing an
   original payment confirmation" [9]. Receipt forgery studies show what ordinary people use for this: Paint, GIMP,
   Preview and Paint3D, with no special skill [12].

A fourth version needs no fake image at all: the overpayment scam, where the "buyer" claims to have paid too much and
asks for the difference back [10][11]. In Brazil, a real scheduled Pix ("agendado") is shown as if it were paid and
then cancelled [17].

## What the official guidance says

All of it says the same thing: the screenshot proves nothing. Check your own account.

- **NPCI** (via PhonePe's 2026 merchant guide) advises verifying incoming payments in your bank account or official
  UPI app "instead of relying on screenshots, SMS messages, or notifications shown by the payer" [13]. NPCI's own
  fraud-awareness page tells users to check in-app notifications from their UPI app [14].
- **PhonePe**: "Don't rely only on screenshots... they can also be easily falsified"; check your transaction
  history, and merchants should use a payment soundbox [9].
- **Airtel Payments Bank**: "Do not trust the screenshots that customers may show you" [15].
- **Mumbai police** (2023 case): check that the payment SMS came from the bank, not from a private mobile number [3].
- **FTC** (US, July 2022): scammers posing as buyers "send you a fake payment notification and hope you send the
  item before you realize it's a scam"; don't accept a mobile payment from someone you don't know; check your own
  account before refunding an "accidental" double payment [10]. Ohio's attorney general and BBB say the same [11][16].
- **Brazil** (Pix guidance from bank-adjacent sites): the only reliable check is the balance in your own bank
  statement; a scheduled Pix is not a payment [17][18].

The point that matters for Kavach: no source says image analysis is a reliable check. A Kavach feature that answers
"this screenshot looks genuine" would contradict every official source and give false comfort. The only safe output
is one-sided: "this screenshot has a sign of editing", and otherwise "no sign found, still check your bank app".

## Signals that can be read from the image alone

| Signal | What it checks | Known weakness |
|---|---|---|
| UPI reference format | UPI's reference (RRN, shown as UTR or UPI Ref No) is exactly 12 digits [19][20]. A value of another length or with letters under a "UTR" label is wrong. | Generators produce valid 12-digit numbers on request [5][7]. The date inside the RRN cannot be checked any more: since 2021 it was `YDDD` + 8 digits, but in April 2024 NPCI let big PSPs use all 12 digits as a plain sequence and told banks to stop validating `YDDD` by 31 May 2024 [19][21]. GPay shows a separate alphanumeric "Google transaction ID" as well [20]. Catches only sloppy fakes such as the `TXN78451296` placeholder in one generator [8]. |
| Pix end-to-end ID | 32 characters: `E`, 8-digit ISPB of the paying bank, `yyyyMMddHHmm` in UTC, 11 alphanumerics [17][18]. The UTC time minus 3 h must match the receipt time; the ISPB must match the named bank. | Much stronger than UPI because the ID carries a timestamp and the bank code, but a forger can copy a real ID [18]. Pix only. |
| Date and time sanity | Receipt time later than the status-bar clock, impossible dates, the 9:41 default clock. | The status bar shows only the time, not the date, so a receipt from yesterday looks like it is "in the future". History screens are often screenshotted days later. A careful forger sets the clock. |
| Font and rendering consistency | Digits in the edited amount drawn in a different font, size, weight or anti-aliasing from the rest of the screen. Mentioned by Moneycontrol [22] and by the IJEDR paper [23]. | Defeated by copying digit glyphs from elsewhere on the same screen, and absent in generator output, which renders everything with one engine. |
| JPEG error level / double compression | An edited region saved fewer or more times than the rest stands out in the error-level map. | Screenshots start as PNG, which has no compression history, so ELA says nothing about them [24][25]. WhatsApp and Facebook recompress every image, which flattens the error levels across the whole picture; one study calls Facebook "the universal antiforensic attack" [25][26]. Generator output is rendered in one pass, so there is no second compression to find [24]. |
| Resampling and screen dimensions | Image size not a phone's native screen size, phone-frame borders, traces of scaling. | WhatsApp rescales images, so genuine forwards also have non-native sizes. Generators can export at native size. |

## Prior work and datasets

- **IJEDR 2026** (student paper, Mumbai) reports 97.4% accuracy on 1,900 UPI screenshots (950 genuine from volunteers,
  950 synthetic fakes) using OCR rules, metadata and a CNN [23]. The dataset is not public, and the test is a random
  70/15/15 split of a curated set, so the number says little about fakes made by tools the authors did not use.
  Their own OCR-rules-only baseline scored 72.3%, "primarily because sophisticated fakes maintain correct textual
  formats".
- **SISTEMASI 2026** (Indonesia): KNN over forensic and OCR features, 97.1% accuracy, but only 160 images (32 test) [27].
- **Google defensive publication 2024**: proposes checking screenshots by matching the extracted details against the
  payment platform's own records [28], which is the bank-app check again, done by the platform.
- **Find it again!** (ICDAR 2023): 988 scanned paper receipts, 163 forged by volunteers, CC BY 4.0 [12]. Paper
  receipts, not phone screenshots.
- **AIForge-Doc** (2026): 3,970 forged and 3,970 authentic document images, one field rewritten by diffusion
  inpainting, CC BY-NC-SA 4.0 [29]. Receipts and forms, not app screenshots. Its card warns that a trivial colour
  shortcut scores 81% on one subset, a reminder of how easily these tests leak.
- **Kled "Fake Payment Proof Pairs"**: real fake screenshots paired with genuine ones from the same app, Southeast
  Asian e-wallets only (GCash, Maya), commercial licence, sample on request [30]. The right kind of data, but not UPI,
  not free, and not something this project can download.
- **Eumnet Docs Real-Based** (Kaggle, MIT): real Ethiopian telebirr receipt screenshots with tampered variants [31].
  Its own readme says the raw screenshots carry real names and numbers; it is excluded here for that reason, and
  it is not UPI.
- **Online checkers** already exist (screenshotchecker.com, validou.com for Pix) [32][18]. validou's Pix check is
  explicit that a valid ID "serves to knock down receipts, not to approve them" [18].

No public, freely licensed set of genuine UPI (or Venmo, Cash App, PayPal) payment screenshots was found. Genuine
screenshots are personal by nature: every one shows a real name, a UPI ID or phone number and a bank.

## What this means for the kill test

- The registered test (PREREG.md) can only use genuine screenshots the user supplies from their own account.
- The two routes need different fakes: edited real screenshots (made from the user's genuine set) and generator
  output (made with fictional details on the generator sites).
- The weakest signals (ELA, dimensions) are weakest exactly on the channel scams use, WhatsApp, so the test runs on
  WhatsApp-forwarded copies.
- Expected outcome, stated before any data: the format and font checks catch sloppy edits; generator fakes with
  auto-generated IDs will be hard to catch. A fail is a likely and useful answer.

## Sources

1. Indian Express, "Man cheats over 200 shopkeepers in Delhi using fake payment app", 29 May 2021. https://indianexpress.com/article/cities/delhi/man-cheats-over-200-shopkeepers-in-delhi-using-fake-payment-app-arrested-police-7335862/
2. Indian Express, "Explained: The Paytm spoof app fraud in which 3 persons were arrested in Mumbai", 12 Jan 2022. https://indianexpress.com/article/explained/paytm-fake-app-case-explained-7719154/
3. Indian Express, "Mumbai: Three arrested for duping restaurants with fake UPI payments", 29 Sep 2023. https://indianexpress.com/article/cities/mumbai/resturants-upi-payments-fraud-three-arrested-police-8961568/
4. CCTV / Beijing Youth Daily, fake "payment successful" pages, 12 Jun 2019. http://news.cctv.com/2019/06/12/ARTIb1qXE4doSiBvQwZSJrTL190612.shtml
5. Mockly payment editor (generator). https://mockly.fun/payment-editor/
6. FakeFrame Google Pay and PhonePe generators. https://fakeframe.toolpool.in/payment/fake-google-pay-screenshot-generator , https://fakeframe.toolpool.in/payment/fake-phonepe-payment-generator
7. ReviewCraft GPay and PhonePe generators. https://www.fakereviewgenerator.com/payment/gpay , https://www.fakereviewgenerator.com/payment/phonepay
8. marksheetgenerator.com payment screenshot generator. https://marksheetgenerator.com/tools/payment-screenshot-generator.html
9. PhonePe blog, "Here's a quick guide to help you avoid becoming a victim of fake payment screenshots", 2 Aug 2023. https://www.phonepe.com/blog/trust-and-safety/heres-a-quick-guide-to-help-you-avoid-becoming-a-victim-of-fake-payment-screenshots-2/
10. FTC consumer alert, "Selling stuff online? Here's how to avoid a scam", 27 Jul 2022. https://consumer.ftc.gov/consumer-alerts/2022/07/selling-stuff-online-heres-how-avoid-scam (quoted via https://www.recordinglaw.com/us-laws/scams-and-fraud/online-shopping-and-marketplace-scams/ ; the FTC page itself did not load for this check)
11. BBB, "Selling used items online? Beware of this overpayment scam", 8 Jan 2021. https://www.bbb.org/article/scams/23570-bbb-scam-alert-selling-used-items-online-beware-of-this-overpayment-scam
12. Martinez Tornes et al., "Receipt Dataset for Document Forgery Detection" (Find it again!), ICDAR 2023. https://l3i-share.univ-lr.fr/2023Finditagain/
13. PhonePe PG, "Fake UPI Payment Scams: How to Identify, Avoid & Stay Safe in 2026", Aug 2026. https://business.phonepe.com/articles/fake-upi-payment-scams-how-to-identify-and-prevent-fraud
14. NPCI, Fraud Awareness. https://www.npci.org.in/fraud-awareness
15. Airtel, "How to Identify Fake Payment Screenshots", 2024. https://www.airtel.in/blog/airtel-upi/how-to-identify-fake-payment-screenshots/
16. Ohio Attorney General, "Tips to avoid scams when selling online", Dec 2022. https://ohioattorneygeneral.gov/Media/Newsletters/Consumer-Advocate/December-2022/Tips-to-avoid-scams-when-selling-online
17. Diogo Puiatti, "Como saber se o comprovante do Pix é falso", Aug 2026. https://diogopuiatti.com.br/como-saber-se-o-comprovante-do-pix-e-falso/
18. validou, "ID da transação do Pix: o que é e como conferir", Sep 2026. https://validou.com/guia/o-que-e-id-da-transacao-pix
19. p2bless glossary, RRN (cites NPCI UPI OC 107, 1 Apr 2021). https://p2bless.com/glossary/rrn/
20. Xflow, "What is an RRN number in UPI", 2026. https://www.xflowpay.com/blog/rrn-retrieval-reference-number
21. Lexplosion, NPCI revised RRN construct, 24 Apr 2024. https://lexplosion.in/npci-revises-retrieval-reference-number-in-upi-to-avoid-duplicates-psps-and-banks-to-implement-revised-rrn-and-remove-validation-of-yddd-by-31st-may-2024/
22. Moneycontrol, "Don't trust the screenshot: How to spot a fake UPI payment", 6 Aug 2026. https://www.moneycontrol.com/news/business/personal-finance/don-t-trust-the-screenshot-how-to-spot-a-fake-upi-payment-13996275.html
23. Singh et al., "An Automated System for Detecting Fake UPI Payment Screenshots Using Image Processing", IJEDR 14(2), Apr 2026. https://rjwave.org/ijedr/papers/IJEDR2602176.pdf
24. Mandala, "Format-Controlled Multi-Scale JPEG Compression Response Analysis for Image-Level Forgery Screening", arXiv 2607.06615, 2026 (limitations: PNG-only workflows give uninformative ELA). https://arxiv.org/abs/2607.06615
25. Hilal and Abou Chakra, "Development of the Error Level Analysis forensic tool for images shared over messaging and social networking applications" (standard ELA fails after WhatsApp/Facebook/Twitter recompression). https://www.worldresearchlibrary.org/up_proc/pdf/1846-15390596449-13.pdf
26. Mire and Malik, "Analysis of Forensic Fingerprints in Facebook Images, the Universal Antiforensic Attack", 2019. https://doi.org/10.1145/3376067.3376088
27. Agusta et al., "Image Forensics Analysis of the Authenticity of Digital Payment Evidence using KNN", SISTEMASI, Jan 2026. https://sistemasi.ftik.unisi.ac.id/index.php/stmsi/article/view/5728
28. Seetharaman and Bulusu, "Payment Screenshot Verification for Fraud Prevention", Technical Disclosure Commons, 25 Oct 2024. https://www.tdcommons.org/dpubs_series/7477
29. Scam.AI, AIForge-Doc v1.0.2. https://huggingface.co/datasets/Scam-AI/AIForge-Doc-v1
30. Kled, Fake Payment Proof Pairs. https://huggingface.co/datasets/useKled/fake-payment-confirmation-screenshots
31. Eumnet Docs Real-Based (Kaggle). https://www.kaggle.com/datasets/yonasabebe/eumnet-docs-real-based
32. screenshotchecker.com, "Fake Venmo, PayPal or Zelle payment? How sellers check", Oct 2026. https://screenshotchecker.com/blog/fake-payment-screenshot-paypal-venmo-cash-app/
