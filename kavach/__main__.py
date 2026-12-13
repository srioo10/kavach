import os
import sys
from pathlib import Path

from kavach import analyze
from kavach.analyze import IMAGE_SUFFIXES
from kavach.links import find_urls


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python -m kavach "<sms text or upi:// link>" | <qr image>')
    arg = sys.argv[1]
    if not arg.strip():
        sys.exit("Nothing to check: the message is empty.")
    path = Path(arg)
    if path.suffix.lower() in IMAGE_SUFFIXES and not os.path.isfile(path) and not find_urls(arg):
        sys.exit(f"{arg}: no such image file.")
    result = analyze(arg)
    print(f"Verdict: {str(result.level).upper()}")
    for fact in sorted(result.facts, key=lambda f: -f.severity):
        print(f"  [{fact.severity}] {fact.text}")
    if not result.facts:
        print("  No warning signs found. This does not prove it is safe.")


if __name__ == "__main__":
    main()
