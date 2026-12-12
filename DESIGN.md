# Kavach design

Goal: someone forwards a suspicious APK, UPI QR, payment link or SMS and gets a plain verdict
(English, Hindi, Tamil) with the reasons. Static checks only: samples are never run, only hashes are stored.

## Scope: global engine, region packs

The engine is global. Region-specific knowledge lives in data packs, not code:

| Part | Global | Per region (pack) |
|---|---|---|
| APK checks (permissions, SMS exfil, Telegram/Firebase C2, accessibility abuse) | yes | |
| Link checks (shorteners, raw IPs, punycode, .apk links) | yes | official domain list |
| SMS lures | | phrases per language |
| Payment QR | EMVCo merchant QR (basis of PIX, QRIS, PayNow, ...) | UPI deep links (India) |

Packs live in `kavach/packs/<code>.py` and are plain data: language detection regexes, negations ("do not share"),
lure patterns per fact id and language, official domains, brand names, two-part suffixes and bare TLDs. The engine
(`sms.py`, `links.py`) owns the fact ids, severities and English sentences in one `KINDS` table, plus everything
generic: sentence splitting, negation windows, shorteners, raw IPs, punycode, look-alike and brand checks. A pack
cannot add an if-branch; it can only add patterns under an id in `KINDS` (adding a new kind of lure is one row there).

All packs are active at once, because a message can come from anywhere. Packs today: `intl` (English lures and app
stores), `in` (India: English, Hindi, Hinglish, Tamil; UPI payee words; .bank.in / gov.in), `us`, `gb`, `br`
(Portuguese, Pix) and `es` (Spain and some Latin America). Sources for the new packs are in `docs/packs/`. A new
country is a new pack file, added to `CODES` in `kavach/packs/__init__.py` and to the file lists in `web/app.js` and
`web/sw.js`. Verdict sentences stay English for now.

## Shape

```
input ──classify──► Apk | UpiQr | Link | Sms
                        │
         per-kind analyzer (pure function) ──► list[Fact]
                        │
         verdict(facts) = worst severity      ──► Verdict(level, facts)
                        │
         wording: template now, LLM later; the LLM may only rephrase facts, never add any
```

- `Fact`: `id` (stable slug, e.g. `upi.scan_to_pay`), `severity` (`info` < `caution` < `danger`), `evidence` (dict of the
  exact values that triggered it), `text` (one English sentence built from the evidence).
- Rules live in one registry per analyzer: a table of `(id, severity, predicate, template)`. Adding a rule is adding a row.
- Verdict level is the max severity. No scoring math the user cannot see.

## Ownership

| Part | Owner | Why |
|---|---|---|
| Disassembly, CFG, IR (`apis`, `strings`, functions) | Meef (C) | one parser, two architectures |
| Manifest permissions, rules, verdicts, wording | Kavach (Python) | rules change often; no recompiling |
| Web app (`web/`, engine runs in the browser via Pyodide) | Kavach | thin shell over `analyze(input) -> Verdict` |

## Meef IR contract for APKs (planned)

Same top-level JSON Meef writes for x86, plus `strings`:

```json
{"apis": [{"name": "Landroid/telephony/SmsManager;->sendTextMessage", "count": 2}],
 "strings": [{"value": "https://api.telegram.org/bot", "count": 1}],
 "functions": [...]}
```

## Order

1. UPI, link and SMS analyzers, fact registry, verdict, tests (no samples needed).
2. Kill test: 3 known Indian SMS-stealer APKs vs 3 F-Droid apps, baksmali + 5 rules as a script. Pass = all 3 caught, 0 false alarms.
3. Only if 2 passes: Meef smali frontend emitting the contract above, Kavach APK analyzer on top.
4. Web app (installable, share target), then wording in Hindi and Tamil.
