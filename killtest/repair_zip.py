"""Rewrite an APK whose ZIP headers were tampered with so analysis tools can open it.

Stealer APKs set bogus compression methods and fake "encrypted" flags on a few entries. Android treats an
unknown method as stored data and ignores the flag, so the app installs, but apktool and zipfile refuse it.
This reads each entry the way Android does and writes a clean copy. Static only: nothing is executed.
"""
import struct, sys, zipfile, zlib


def entries(path):
    with zipfile.ZipFile(path) as z, open(path, "rb") as f:
        for info in z.infolist():
            f.seek(info.header_offset)
            hdr = f.read(30)
            name_len, extra_len = struct.unpack("<HH", hdr[26:30])
            f.seek(info.header_offset + 30 + name_len + extra_len)
            raw = f.read(info.compress_size)
            # Android: deflate if method 8, anything else is read as stored.
            data = zlib.decompress(raw, -15) if info.compress_type == zipfile.ZIP_DEFLATED else raw
            yield info.filename, data, info.compress_type not in (0, 8) or info.flag_bits & 1


def repair(src, dst):
    fixed = []
    with zipfile.ZipFile(dst, "w", zipfile.ZIP_DEFLATED) as out:
        for name, data, tampered in entries(src):
            out.writestr(name, data)
            if tampered:
                fixed.append(name)
    return fixed


if __name__ == "__main__":
    print("tampered entries:", repair(sys.argv[1], sys.argv[2]))
