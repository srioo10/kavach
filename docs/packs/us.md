# US pack sources

Read on Dec 12 2026. Only official sources. Where a source quotes a scam text, the test file uses that quote and
says so; every other test message was written by us from the descriptions below.

| Source | What it gave the pack |
|---|---|
| FBI IC3, "Smishing Scam Regarding Debt for Road Toll Services", I-041224-PSA, Apr 12 2024: https://www.ic3.gov/PSA/2024/PSA240412 | Quoted toll text ("We've noticed an outstanding toll amount of $12.51 on your record. To avoid a late fee of $50.00, visit ..."). `sms.toll` |
| FTC, "Got a text about unpaid tolls? It's probably a scam", Jan 17 2025: https://consumer.ftc.gov/consumer-alerts/2025/01/got-text-about-unpaid-tolls-its-probably-scam | Unpaid-toll lure, advice to contact the toll agency through a site you know. `sms.toll` |
| FTC Data Spotlight, "Top text scams of 2024", Apr 2025: https://www.ftc.gov/news-events/data-visualizations/data-spotlight/2025/04/top-text-scams-2024 | The five top lures: package redelivery fee (USPS), task jobs rating products or apps, fake fraud alerts, toll notices naming SunPass and FasTrak, "wrong number" texts. `sms.parcel_fee`, `sms.job_offer`, `sms.account_blocked`, `sms.toll` |
| FTC consumer alert, "Heard about the waiting package phishing scam?", Sept 2020: https://consumer.ftc.gov/consumer-alerts/2020/09/heard-about-waiting-package-phishing-scam | Quoted text ("we came across a parcel from March pending for you. Kindly claim ownership and schedule for deliver here"). `sms.parcel_fee` |
| FTC, "How to recognize and report spam text messages": https://consumer.ftc.gov/articles/how-recognize-and-report-spam-text-messages | "noticed some suspicious activity on your account", prizes and gift cards, package notifications. `sms.account_blocked`, `sms.reward` |
| FTC, "Job scams": https://consumer.ftc.gov/articles/job-scams | "make thousands of dollars a month working from home", "be your own boss". `sms.job_offer` |
| USPIS, "Smishing: Package Tracking Text Scams": https://www.uspis.gov/news/scam-article/smishing | USPS texts only after you ask for tracking and never carry a link; check on USPS.com. `sms.parcel_fee`, usps.com |
| IRS, "Dirty Dozen" IR-2022-121: https://irs.gov/newsroom/dirty-dozen-scammers-use-every-trick-in-their-communication-arsenal-to-steal-your-identity-personal-financial-information-money-and-more | "The IRS does not initiate contact with taxpayers by email to request personal or financial information"; "stimulus payments" texts. `sms.tax_refund` |

Official domains (each opened on Dec 12 2026 and landed on the brand's own site): usps.com, irs.gov, sunpass.com
(403 to scripts), bayareafastrak.org, e-zpassiag.com (406 to scripts), e-zpassny.com, chase.com, bankofamerica.com,
wellsfargo.com, paypal.com and paypal.me (403 to scripts, redirect to paypal.com).

Not covered: "wrong number" texts (the first message is harmless by design), the many other state toll agencies.
