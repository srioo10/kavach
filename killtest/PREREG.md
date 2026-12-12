# APK kill test (registered 2026-12-12, before any sample was downloaded)

Question: can 5 static rules over decompiled smali + manifest tell Indian SMS-stealer APKs from ordinary apps,
including legitimate SMS and Telegram apps?

Samples (MalwareBazaar, sha256 prefix):
- de23cdf0fd8dd42c "RTO Challan.apk" (tags india, RTO)
- b2be8ef1895f4298 "MGL GAS BILL UPDATE.apk" (tags india, infostealer)
- 2e9ee9a125aa062d "PM KISAN YOJANA pop09.apk" (tags REWARDSTEAL, banking trojan)
- extra, reported separately, not counted: 3408f14720eff6ff "SBI Bank.apk" (Dex2C = code compiled to native)

Benign (F-Droid, chosen to be hard): QKSMS (SMS app), Simple SMS Messenger (SMS app), Telegram FOSS (talks to Telegram).

Rules:
- R1 reads incoming SMS: manifest has RECEIVE_SMS or READ_SMS, and smali uses SmsMessage (createFromPdu / getMessageBody) or the SMS content provider.
- R2 exfil channel in strings: api.telegram.org/bot, firebaseio.com, or a hardcoded http(s) URL with a raw IP.
- R3 forwards SMS: SmsManager sendTextMessage present together with RECEIVE_SMS.
- R4 abuse surface: BIND_ACCESSIBILITY_SERVICE or BIND_NOTIFICATION_LISTENER_SERVICE declared.
- R5 legitimate SMS app: declares the SMS_DELIVER intent filter (required to be a default SMS app).

Flag = R1 and (R2 or R3) and not R5.

Pass: all 3 counted stealers flagged and 0 of 3 benign flagged. Anything else is a fail and is reported as one.
Static only: samples stay zipped until decoded in an isolated folder, are never installed or run, and only hashes are kept in git.

## Deviations (recorded before running the rules)
- QKSMS and Telegram FOSS are no longer on F-Droid; Simple SMS was renamed. Used the direct successors in the same roles:
  QUIK SMS (dev.octoshrimpy.quik.fdroid, a QKSMS fork), Fossify Messages (org.fossify.messages, formerly Simple SMS),
  Telegram X FOSS (org.thunderdog.challegram).
- All 4 malware APKs had tampered ZIP headers (bogus compression methods, fake encryption flags) that made apktool
  refuse them. They were rewritten with repair_zip.py, which reads entries the way Android does. The gas-bill sample
  also has a corrupt resources.arsc, so its code was decoded without resources; manifests are read with androguard.
