# Dropper kill test v2 result (2026-12-12)

**FAIL as registered: 4 of 6 malicious flagged (bar was 5), 1 of 7 benign flagged (bar was 0).**
No deviations: every registered sample and app was used.

```
sample                       D1 D2 D3 v1  flag
mal_govt_laptops             .  .  .  .   -
mal_mparivahan               x  .  x  .   FLAG
mal_vehicle_challan          x  .  x  .   FLAG
mal_invitation_card          .  .  .  .   -
mal_marriage_invite          x  .  x  .   FLAG
mal_mparivahan_2             x  .  .  .   FLAG
ben_fdroid                   .  .  x  .   FLAG
ben_droidify / aurora / mindustry / quik_sms / fossify / telegram_x: nothing fired
```

v1 was only run on the two unflagged malicious samples; it cannot unflag anything, so it does not change the verdict.

## What went wrong

- **False alarm (F-Droid client):** D3 fired on `org/bouncycastle/pqc/legacy/picnic/lowmcL5.bin.properties`, a gzip
  file from the BouncyCastle crypto library. The registered list of known formats left out gzip. A spec gap, not a
  tuning choice; fixing it after seeing this data would not count.
- **Govt-Laptops** is not a dropper. It asks for SEND_SMS, READ_CONTACTS and location: an SMS worm that texts its
  link to your contacts. No rule covered "sends SMS without being an SMS app".
- **Invitation card** asks for REQUEST_INSTALL_PACKAGES but ships no visible payload, so it likely downloads the
  second stage at run time. A static check of the APK alone cannot see that.

## What held up

- D1 (tampered ZIP headers) fired on 4 of 6 v2 malware, all 4 v1 malware, and 0 of 7 benign apps. It is the one
  signal that survived both rounds, but 11 samples is far too few to call it a detector.

## Decision

Kavach will not claim APK malware detection. The APK check stays out until a larger registered test passes.
The SMS, link and UPI checks are the product.
