"""Dropper rules from PREREG_v2.md. usage: dropper.py <label>=<original apk> ...  (label starts with mal/ben)"""
import collections, io, math, struct, sys, zipfile
sys.path.insert(0, __import__("os").path.dirname(__file__))
from repair_zip import entries
from androguard.core.apk import APK

KNOWN = (b"\x89PNG", b"\xff\xd8\xff", b"GIF8", b"RIFF", b"OggS", b"ID3", b"\xff\xfb", b"PK\x03\x04", b"\x7fELF",
         b"dex\n", b"OTTO", b"\x00\x01\x00\x00", b"wOFF", b"wOF2", b"true")
MEDIA_EXT = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".ogg", ".mp3", ".mp4", ".m4a", ".wav", ".ttf", ".otf")


def entropy(b):
    c = collections.Counter(b)
    return -sum(v / len(b) * math.log2(v / len(b)) for v in c.values()) if b else 0.0


def is_mp4(b):
    return b[4:8] == b"ftyp"


def check(path):
    with zipfile.ZipFile(path) as z:
        d1 = any(i.compress_type not in (0, 8) or i.flag_bits & 1 for i in z.infolist())
    files = {n: d for n, d, _ in entries(path)}
    import tempfile, os
    with tempfile.NamedTemporaryFile(suffix=".apk", delete=False) as t:
        clean = t.name
    from repair_zip import repair
    repair(path, clean)
    installs = "android.permission.REQUEST_INSTALL_PACKAGES" in APK(clean).get_permissions()
    os.unlink(clean)
    d2 = d3 = False
    for n, d in files.items():
        top_dex = "/" not in n and n.startswith("classes") and n.endswith(".dex")
        if top_dex:
            continue
        if d[:4] == b"dex\n":
            d2 = True
        elif d[:4] == b"PK\x03\x04":
            try:
                names = zipfile.ZipFile(io.BytesIO(d)).namelist()
                d2 |= "AndroidManifest.xml" in names or "classes.dex" in names
            except zipfile.BadZipFile:
                pass
        elif (len(d) >= 500_000 and not n.lower().endswith(MEDIA_EXT) and not d.startswith(KNOWN)
              and not is_mp4(d) and entropy(d[:65536]) >= 7.9):
            d3 = True
    return {"D1": d1, "D2": installs and d2, "D3": installs and d3}


if __name__ == "__main__":
    rows = [(a.split("=", 1)[0], check(a.split("=", 1)[1])) for a in sys.argv[1:]]
    print(f"{'sample':28} D1 D2 D3 flag")
    for l, r in rows:
        f = any(r.values())
        print(f"{l:28} " + "  ".join("x" if r[k] else "." for k in ("D1", "D2", "D3")) + ("  FLAG" if f else "  -"))
    print("(v1 rules are run separately with run.py and OR-ed in)")
