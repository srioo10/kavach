import os
from pathlib import Path

from kavach import links, sms, upi
from kavach.facts import Fact, Severity, verdict

IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def _text_facts(text):
    if text.strip().lower().startswith("upi:"):
        return upi.analyze_uri(text)
    return sms.analyze_text(text)


def analyze_qr_text(text):
    """Text decoded from a QR code -> UPI checks for upi:// codes, link checks for anything else."""
    if text.strip().lower().startswith("upi:"):
        return verdict(upi.analyze_uri(text))
    return verdict(links.analyze_text(text))


def analyze(text_or_image_path):
    """Image -> QR -> UPI or link checks; upi:// text -> UPI checks; anything else -> SMS and link checks."""
    path = Path(text_or_image_path)
    # os.path.isfile, not Path.is_file: on Python 3.12 a long message ending in ".jpg" raises "File name too long"
    if path.suffix.lower() in IMAGE_SUFFIXES and os.path.isfile(path):
        decoded = upi.decode_qr(path)
        if decoded is None:
            return verdict([Fact("qr.unreadable", Severity.CAUTION, {"path": str(path)},
                                 "No QR code could be read from this image, so nothing was checked.")])
        return analyze_qr_text(decoded)
    return verdict(_text_facts(text_or_image_path))
