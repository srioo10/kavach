"""Kill test from PREREG.md: apply the five registered rules to decoded APKs and print the verdict table.

usage: run.py <label>=<apk path>:<apktool dir> ...   (label starts with 'mal' or 'ben')
The manifest is read with androguard from the (repaired) APK; code and strings come from apktool's smali.
"""
import os, re, sys
from androguard.core.apk import APK

CODE_READS_SMS = ("Landroid/telephony/SmsMessage;->createFromPdu", "Landroid/telephony/SmsMessage;->getMessageBody",
                  "content://sms")
EXFIL = re.compile(r'const-string[^"]*"[^"]*(api\.telegram\.org/bot|firebaseio\.com|https?://\d{1,3}(\.\d{1,3}){3})')
SEND_SMS = "Landroid/telephony/SmsManager;->sendTextMessage"


def smali_text(d):
    for root, _, files in os.walk(d):
        for f in files:
            if f.endswith(".smali"):
                with open(os.path.join(root, f), errors="replace") as fh:
                    yield fh.read()


def rules(apk_path, smali_dir):
    m = APK(apk_path).get_android_manifest_axml().get_xml().decode(errors="replace")
    code = "\n".join(smali_text(smali_dir))
    r = {
        "R1": ("RECEIVE_SMS" in m or "READ_SMS" in m) and any(s in code for s in CODE_READS_SMS),
        "R2": bool(EXFIL.search(code)),
        "R3": SEND_SMS in code and "RECEIVE_SMS" in m,
        "R4": "BIND_ACCESSIBILITY_SERVICE" in m or "BIND_NOTIFICATION_LISTENER_SERVICE" in m,
        "R5": "SMS_DELIVER" in m,
    }
    r["flag"] = r["R1"] and (r["R2"] or r["R3"]) and not r["R5"]
    return r


if __name__ == "__main__":
    rows = []
    for arg in sys.argv[1:]:
        label, rest = arg.split("=", 1)
        apk, d = rest.split(":", 1)
        rows.append((label, rules(apk, d)))
    print(f"{'sample':28} R1 R2 R3 R4 R5 flag")
    for label, r in rows:
        print(f"{label:28} " + "  ".join("x" if r[k] else "." for k in ("R1", "R2", "R3", "R4", "R5")) + ("  FLAG" if r["flag"] else "  -"))
    mal = [r["flag"] for l, r in rows if l.startswith("mal")]
    ben = [r["flag"] for l, r in rows if l.startswith("ben")]
    ok = all(mal) and not any(ben)
    print(f"stealers flagged {sum(mal)}/{len(mal)}, benign flagged {sum(ben)}/{len(ben)} -> {'PASS' if ok else 'FAIL'}")
