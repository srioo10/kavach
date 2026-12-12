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
            tampered = info.compress_type not in (0, 8) or info.flag_bits & 1
            data = _read(f, info, tampered)
            yield info.filename, data, tampered


def _read(f, info, tampered):
    start = f.tell()
    if not tampered:
        raw = f.read(info.compress_size)
        return zlib.decompress(raw, -15) if info.compress_type == zipfile.ZIP_DEFLATED else raw
    # Bogus method: the bytes are either deflated or stored, and either size field may be fake.
    # Accept deflate only when it yields the declared size; otherwise read stored bytes.
    # Seen in the wild: compressed size 0 (RTO sample) or smaller than the real stored length (gas-bill sample).
    if 0 < info.compress_size != info.file_size:
        try:
            out = zlib.decompress(f.read(info.compress_size), -15)
            if len(out) == info.file_size:
                return out
        except zlib.error:
            pass
        f.seek(start)
    return f.read(info.file_size)  # Android reads stored data by its uncompressed size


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
