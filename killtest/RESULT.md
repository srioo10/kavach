# APK kill test result (2026-12-12)

**FAIL as registered: 0 of 3 stealers flagged, 0 of 3 benign flagged.**

```
sample                       R1 R2 R3 R4 R5 flag
mal_rto_challan              .  .  .  .  .  -
mal_mgl_gas_bill             .  .  .  .  .  -
mal_pm_kisan                 .  .  .  .  .  -
ben_quik_sms                 x  .  .  .  x  -
ben_fossify_messages         x  .  .  .  x  -
ben_telegram_x               .  .  .  .  .  -
extra_sbi_dex2c (not counted) .  .  .  .  .  -
```

The rule R5 (default-SMS-app filter) correctly spared both real SMS apps, which do read SMS (R1).

## Why it failed

The premise behind every rule was that the stealer's behaviour is visible in the APK the victim receives. It is not:
all four samples are droppers. Each requests REQUEST_INSTALL_PACKAGES and none requests any SMS permission. The real
stealer is a second stage:

| Sample | Second stage |
|---|---|
| PM-KISAN | plain `assets/base.apk` |
| RTO challan | 3 encrypted asset blobs (entropy 8.00) + a native library |
| MGL gas bill | 5 encrypted asset blobs (entropy 8.00) |
| SBI (extra) | encrypted `.dex`, `.so`, `.bin` under Arabic-letter file names |

All four (and the PM-KISAN payload) also tamper with ZIP headers (bogus compression method, fake encryption flag,
fake sizes) so that analysis tools refuse the file while Android installs it.

## Exploratory (not registered, n = 1)

The PM-KISAN payload `assets/base.apk` (sha256 prefix b9cd184837887c73) requests RECEIVE_SMS, READ_SMS and SEND_SMS
and is flagged by the registered rules (R1 + R3). Its exfiltration endpoint is not in plain strings.

## Next

Register a dropper test on fresh samples before looking at them: tampered ZIP headers, install-packages permission
with an embedded APK/dex or large encrypted assets. Hard negatives: app stores and installers that legitimately use
REQUEST_INSTALL_PACKAGES, and apps with large compressed assets.
