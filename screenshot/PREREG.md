# Payment screenshot kill test (registered 2026-12-12, before any test image was collected)

Question: from the image alone, can 5 simple signals flag fake UPI "payment successful" screenshots often enough to
be worth a Kavach feature, without accusing genuine ones?

Kavach would only ever say "this screenshot shows a sign of editing" or "no sign found, still check your bank app".
It never says a screenshot is genuine (see RESEARCH.md for why).

## Scope

UPI screens from Google Pay, PhonePe and Paytm, Indian English UI. Pix, Venmo, Cash App and PayPal are out of this
test because no genuine screenshots of them can be obtained here.

## Signals

The image is read with Tesseract OCR (version recorded in RESULT.md). The **amount line** is the OCR line with the
largest text height that contains `₹` or a number with Indian digit grouping. The **status-bar clock** is the
`H:MM` or `HH:MM` token in the top 6% of the image. A signal that cannot find what it needs **abstains**: it does
not fire.

- **S1 reference format.** If a label `UTR`, `UPI Ref No`, `UPI Reference`, `UPI transaction ID` or `Ref No` is
  present, the token after it (spaces removed) must be exactly 12 digits. Fires if the label is present and no such
  value follows. No date check inside the number (NPCI dropped it in 2024).
- **S2 clock.** Fires if the status-bar clock reads 9:41 or 09:41, or if a time printed on the receipt is 1 to 360
  minutes later than the status-bar clock (12-hour times resolved with the receipt's AM/PM).
- **S3 digit glyphs.** For each digit in the amount that also appears elsewhere on the screen at a height within
  15%, crop both, scale to the same height and take the normalised cross-correlation. The score is the lowest one.
  Fires if it is below T3. Abstains if no digit is shared.
- **S4 local error level.** Recompress the file as JPEG quality 90 and take the mean absolute difference inside the
  amount line box, divided by the median of the same value over all other OCR text lines. Fires if above T4.
- **S5 frame and shape.** Fires if the long-to-short side ratio is outside 1.70 to 2.40, or a uniform border of 8 px
  or more surrounds a rounded rectangle (a phone-frame mockup).

**Flag = any signal fires.**

T3 and T4 are the only tuned numbers. Each is set on the calibration genuine screenshots alone, at the value where
5% of them fire. No fake image is used to set anything. The thresholds are committed in code before the test split
is run.

## Data

- **Genuine (G0):** screenshots from the user's own UPI apps, supplied by the user (see the last section). Nothing
  from the web.
- **Edited fakes, made here from each genuine screenshot after the threshold commit:**
  - **E1 retype:** the amount is covered with the sampled background colour and a new amount is typed in DejaVu Sans
    (or Roboto if installed) at the original cap height. Saved as PNG.
  - **E2 glyph splice:** the new amount is built from digit glyphs cut from the same screenshot and pasted in.
    The new amount uses only digits that occur elsewhere on that screen. Saved as PNG.
  - The new amount is the old one with one more digit (for example 450 to 4500), a typical forgery.
- **Generator fakes (GEN):** 40 screens from at least 3 of the generator sites listed in RESEARCH.md [5]-[8], made
  with invented names and amounts and the site's default look, exported as PNG.
- **Channel:** every image, genuine and fake, is sent through WhatsApp as a normal photo (not as a document) and the
  received copy is saved. The test runs on the received copies, because that is how scam screenshots arrive.

**Splits.** Genuine screenshots are assigned once, by a seeded script (seed 0), one third to calibration and two
thirds to test. E1 and E2 copies of a screenshot stay in its split. GEN: 10 calibration (unused for thresholds,
only to check the code runs), 30 test.

## Pass bar

On the test split, WhatsApp copies:

- false alarms on genuine screenshots at most 10%, **and**
- fakes caught at least 70%, taken as the plain mean of the catch rates on E1, E2 and GEN, so no fake type can
  carry the others.

Anything else is a fail and is written up as one. Per-signal rates, the unforwarded originals and per-app numbers
are reported too but do not change the verdict. An abstaining screenshot counts as not flagged.

## If it fails

The feature does not ship in Kavach. RESEARCH.md, this file and RESULT.md stay as the write-up. No rerun with new
thresholds or new signals on this data; a second try needs a new PREREG and new screenshots.

## Privacy

Real screenshots never enter git. They live outside the repo (default `~/kavach-shots-private/`), and only
aggregate numbers and per-file results keyed by SHA-256 are committed. Edited fakes made from them are personal data
too and stay in the same private folder.

## Data the user must provide

No public, freely licensed set of genuine UPI payment screenshots exists (RESEARCH.md), so the test cannot start
until the user supplies these:

1. **At least 45 genuine screenshots, 60 preferred.** With 30 genuine test images the bar allows at most 3 false
   alarms; fewer images make the 10% bar meaningless.
2. **From at least 2 of GPay, PhonePe and Paytm, with at least 10 from each app used.**
3. **A mix of screens:** the "payment successful" screen right after paying, and the transaction details screen
   opened later from history. Payments you sent are fine; those are the screens scammers fake. Light and dark mode
   if you use both. Spread over several days.
4. **Unedited and uncropped.** Take them with the phone's normal screenshot button. Do not blur anything: blur is
   itself an edit and would make every genuine image look tampered. If a field must be hidden, cover it with a
   solid black box and list which fields you covered; the same fields will be boxed on every fake so the box does
   not give the answer away.
5. **Two copies of each:** the original file from the phone, and the copy you get after sending it to yourself on
   WhatsApp as a normal photo.
6. **Where:** `~/kavach-shots-private/original/` and `~/kavach-shots-private/whatsapp/`, same file names. Not inside
   the kavach repo.

## Amendment 1 (2026-12-12, before any image was collected)

Collecting 45-60 fresh "payment successful" screens would take the user months of real payments. Changed so the
genuine set can come from payment history:
- Genuine set: 60-100 transaction-detail screens opened from payment history in the user's own UPI apps (at least 2
  apps, at least 10 per app), plus any "payment successful" screens the user already has. Optional: a few Rs 1
  transfers between the user's own accounts to add fresh success screens.
- Fakes are made from the same screen type, so layout alone cannot give the answer: E1 and E2 are edits of genuine
  history screens; GEN uses generator screens only if a generator offers a transaction-detail layout for that app,
  otherwise GEN is dropped and the README says the test did not cover generator fakes.
- Results are reported per screen type (history vs success) when both exist.
Everything else (signals, thresholds set on genuine calibration images only, WhatsApp channel, pass bar) is unchanged.
