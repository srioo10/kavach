import sys

from kavach import analyze


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python -m kavach "<sms text or upi:// link>" | <qr image>')
    result = analyze(sys.argv[1])
    print(f"Verdict: {str(result.level).upper()}")
    for fact in sorted(result.facts, key=lambda f: -f.severity):
        print(f"  [{fact.severity}] {fact.text}")
    if not result.facts:
        print("  No warning signs found. This does not prove it is safe.")


if __name__ == "__main__":
    main()
