# GB pack sources

Read on Dec 12 2026. Only official sources. Quoted texts in the test file say which source they came from; the rest
were written by us.

| Source | What it gave the pack |
|---|---|
| Royal Mail, "Spot the scam" examples: https://www.royalmail.com/help/scam-examples | Quoted texts: "Your item intended to arrive tomorrow is now returned to our local facility", "Your item is at our warehouse, where it will be held until [date]", "Your item due to arrive tomorrow has been sent back to our handling facility", customs duty email, "the delivery address provided was incomplete". `sms.parcel_fee` |
| PSNI, "WhatsApp family impersonation scam": https://www.psni.police.uk/safety-and-support/keeping-safe/scams-and-fraud/whatsapp-family-impersonation-scam | Quoted conversation: "Mum I've changed number from provider this is my new number...", "my account is blocked so I can't transfer anything", "Hey mum, it's me...". Advice: call the number you already have. `sms.new_number`, `sms.account_blocked` |
| GOV.UK (HMRC), "Report suspicious HMRC emails, texts...": https://www.gov.uk/government/organisations/hm-revenue-customs/contact/reporting-fraudulent-emails | HMRC "will never send a notification of a tax rebate" by text; forward to 60599. `sms.tax_refund` |
| GOV.UK (HMRC), "Examples of phishing emails, suspicious phone calls and texts": https://www.gov.uk/government/publications/phishing-and-bogus-emails-hm-revenue-and-customs-examples/phishing-emails-and-bogus-contact-hm-revenue-and-customs-examples | Tax refund texts; Customs Duty scam for "a valuable parcel which does not exist". `sms.tax_refund`, `sms.parcel_fee` |
| NCSC, "How to spot a scam email, text message or call": https://www.ncsc.gov.uk/collection/phishing-scams/spot-scams | Authority, urgency, "within 24 hours"; "Don't use the numbers or address in the message". Wording of the advice. |

Official domains (each opened on Dec 12 2026 and landed on the brand's own site): gov.uk (covers hmrc.gov.uk and
DVLA), royalmail.com and parcelforce.com (403 to scripts), evri.com, dpd.co.uk, barclays.co.uk, barclays.com,
hsbc.co.uk, lloydsbank.com, natwest.com, santander.co.uk, santander.com.

Not covered: Action Fraud's own pages (not fetched; PSNI quotes its figures), Ofcom (no lure wording found there).
