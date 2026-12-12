# Dropper kill test v2 (registered 2026-12-12, before the new samples were downloaded or inspected)

Why: v1 failed because every sample was a dropper (RESULT.md). v2 tests rules aimed at the dropper stage, on fresh samples.

Malicious (MalwareBazaar tag india/rewardsteal, not used in v1; sha256 prefix):
7f38233d6efb651d Govt-Laptops.apk, 909eceed253fd718 mParivahan.apk, 61344919db462bc6 Vehicle challan(2).apk,
fc341a1770ea2e61 Invitation card.apk, fb685ef1a4408e67 Marriage Invitation Card.apk, 1e7ebdcef5d6a5ab mparivahan-1771333307307.apk

Benign (F-Droid), chosen to trip these rules: F-Droid client, Droid-ify, Aurora Store (all install other apps),
Mindustry (large binary assets), QUIK SMS, Fossify Messages, Telegram X FOSS.

Rules (all static, on the original APK file):
- D1 tampered ZIP: some entry has a compression method other than stored/deflate, or the encryption flag set.
- D2 embedded app: REQUEST_INSTALL_PACKAGES and an entry other than top-level classesN.dex that is a dex file or a ZIP
  containing AndroidManifest.xml or classes.dex.
- D3 opaque blob: REQUEST_INSTALL_PACKAGES and a non-media entry of at least 500 KB whose first 64 KB have entropy of at
  least 7.9 bits/byte and whose magic is not a known format (PNG, JPEG, GIF, WebP, OGG, MP3, MP4, ZIP, ELF, font, dex).
- v1 flag (R1 and (R2 or R3) and not R5) is kept for direct stealers.

Flag = D1 or D2 or D3 or v1.
Pass: at least 5 of 6 malicious flagged and 0 of 7 benign flagged. Anything else is a fail.
