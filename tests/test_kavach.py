import subprocess
import sys

import cv2
import numpy as np
import pytest

from kavach import Severity, analyze, verdict
from kavach.links import analyze_url
from kavach.upi import analyze_uri, format_inr, parse

DANGER, CAUTION, INFO = Severity.DANGER, Severity.CAUTION, Severity.INFO


def ids(result):
    return {f.id for f in result.facts}


# --- verdict -------------------------------------------------------------

def test_severity_order_and_empty_verdict():
    assert INFO < CAUTION < DANGER
    assert verdict([]).level == INFO


# --- UPI -----------------------------------------------------------------

@pytest.mark.parametrize("amount, text", [
    ("4999", "₹4,999"), ("123456", "₹1,23,456"), ("10000000", "₹1,00,00,000"),
    ("999", "₹999"), ("1250.5", "₹1,250.50"),
])
def test_indian_amount_format(amount, text):
    assert format_inr(amount) == text


def test_fixed_amount_qr_says_it_sends_money():
    result = analyze("upi://pay?pa=merchant@ybl&pn=Ramesh%20Kumar&am=4999&cu=INR")
    assert result.level == DANGER
    fact = next(f for f in result.facts if f.id == "upi.scan_to_pay")
    assert fact.text == ("Scanning this QR SENDS ₹4,999 to merchant@ybl (name: Ramesh Kumar). "
                         "You never scan a QR to receive money.")
    assert fact.evidence["pa"] == "merchant@ybl"


def test_shop_qr_without_amount_is_info():
    result = analyze("upi://pay?pa=sharmastores@okaxis&pn=Sharma%20General%20Stores&mc=5411&cu=INR")
    assert result.level == INFO
    assert "upi.merchant" in ids(result)


def test_blank_name_and_foreign_currency_are_caution():
    result = analyze("upi://pay?pa=9876543210@paytm&pn=%20&cu=USD")
    assert result.level == CAUTION
    assert {"upi.no_name", "upi.foreign_currency"} <= ids(result)


def test_official_sounding_payee_name():
    assert "upi.official_name" in {f.id for f in analyze_uri("upi://pay?pa=x123@ibl&pn=Electricity%20Board%20Refund")}


@pytest.mark.parametrize("uri", ["upi://pay?pn=NoPayee&am=10", "upi://pay?pa=notavpa&am=10", "upi://collect?pa=a@ybl",
                                 "upi:garbage%%", "UPI://PAY?"])
def test_malformed_uri(uri):
    result = analyze(uri)
    assert ids(result) == {"upi.malformed"}
    assert result.level == CAUTION


def test_garbage_amount():
    assert "upi.bad_amount" in {f.id for f in analyze_uri("upi://pay?pa=a@ybl&pn=A&am=abc")}


def test_parse_keeps_missing_fields_as_none():
    p = parse("upi://pay?pa=a@ybl&pn=Asha&tn=rent")
    assert p["pa"] == "a@ybl" and p["tn"] == "rent" and p["am"] is None and p["mode"] is None
    assert parse("https://example.com") is None


def test_qr_image_round_trip(tmp_path):
    uri = "upi://pay?pa=lucky.draw@ybl&pn=KBC%20Lottery&am=12500&cu=INR"
    qr = cv2.QRCodeEncoder.create().encode(uri)
    qr = cv2.copyMakeBorder(cv2.resize(qr, None, fx=8, fy=8, interpolation=cv2.INTER_NEAREST),
                            40, 40, 40, 40, cv2.BORDER_CONSTANT, value=255)
    path = tmp_path / "qr.png"
    cv2.imwrite(str(path), qr)
    result = analyze(str(path))
    assert result.level == DANGER
    assert any("₹12,500" in f.text for f in result.facts)
    assert "upi.official_name" in ids(result)


def test_image_without_qr(tmp_path):
    path = tmp_path / "blank.png"
    cv2.imwrite(str(path), np.full((200, 200), 255, np.uint8))
    assert ids(analyze(str(path))) == {"qr.unreadable"}


# --- links ---------------------------------------------------------------

@pytest.mark.parametrize("url, fact_id", [
    ("http://sbi.co.in.kyc-verify.top/login", "link.lookalike"),
    ("https://hdfcbsnk.com/netbanking", "link.lookalike"),
    ("https://icicbank.com", "link.lookalike"),
    ("https://hdfcbank.in/update", "link.lookalike"),
    ("https://xn--sbi-qpa.com", "link.lookalike"),
    ("https://sbi-yono-rewards.com", "link.brand_name"),
    ("http://103.21.58.4/kyc", "link.raw_ip"),
    ("https://bit.ly/3xYz9", "link.shortener"),
    ("https://files.example.net/SBI_Rewards.apk", "link.apk"),
])
def test_bad_links(url, fact_id):
    assert fact_id in {f.id for f in analyze_url(url)}


@pytest.mark.parametrize("url", ["https://www.onlinesbi.sbi/", "https://echallan.parivahan.gov.in/index",
                                 "https://www.incometax.gov.in/iec/foportal", "https://uidai.gov.in"])
def test_official_links_are_info(url):
    facts = analyze_url(url)
    assert [f.id for f in facts] == ["link.official"]


# --- SMS -----------------------------------------------------------------

SCAMS = [
    "Dear Consumer, your electricity power will be disconnected tonight at 9.30 PM because your previous month bill "
    "was not updated. Please immediately contact our electricity officer 9876501234.",
    "Dear SBI user, your YONO account will be blocked today. Update your PAN card immediately: "
    "http://sbi-yono-kyc.in/update",
    "Your vehicle has an unpaid e-challan of Rs.500. Pay now to avoid court action: https://echallan-parivahan.top/pay",
    "HDFC Bank: Your 7,850 reward points expire today. Redeem now at https://bit.ly/hdfc-rwd",
    "Your KYC is pending. To complete it, download the app from https://kyc-update.online/SBI_KYC.apk",
    "Sir I am calling from ICICI customer care. Please share the OTP you received to stop the debit.",
    "To get your refund please install AnyDesk and tell me the 9 digit code.",
]


@pytest.mark.parametrize("sms", SCAMS)
def test_scam_sms_is_flagged(sms):
    assert analyze(sms).level >= CAUTION


def test_lure_plus_unofficial_link_is_danger():
    result = analyze(SCAMS[1])
    assert result.level == DANGER
    assert {"sms.account_blocked", "sms.kyc", "sms.lure_with_link", "link.brand_name"} <= ids(result)


def test_disconnection_lure_without_link_is_caution():
    result = analyze(SCAMS[0])
    assert result.level == CAUTION
    assert "sms.disconnection" in ids(result)


def test_otp_request_and_remote_app_are_danger():
    assert analyze(SCAMS[5]).level == DANGER
    assert "sms.remote_app" in ids(analyze(SCAMS[6]))


# False-positive guards: real messages that must not be called dangerous.
BENIGN = [
    "482913 is your OTP for txn of Rs.1,250.00 at AMAZON on HDFC Bank card XX1234. Valid for 10 mins. "
    "Do not share OTP with anyone. -HDFC Bank",
    "Never share your OTP, PIN or CVV with anyone. SBI never asks for these. -SBI",
    "Rs.500.00 debited from A/c XX1234 on 12-12-26 to VPA rameshk@ybl. Not you? Call 18001234 to block UPI. -SBI",
    "Your Amazon order #405-1234567 is out for delivery today. Track: https://amzn.in/d/8xkP2Qa",
    "Dear Customer.Your Delhivery shipment 1234567890 will be delivered by 7 PM. Rs.0 to pay.",
    "Challan No. DL1234 for your vehicle DL3CAB1234 has been issued. Check at https://echallan.parivahan.gov.in",
]


@pytest.mark.parametrize("sms", BENIGN)
def test_benign_sms_is_not_danger(sms):
    assert analyze(sms).level <= CAUTION


def test_bank_otp_message_is_info():
    assert analyze(BENIGN[0]).level == INFO
    assert analyze(BENIGN[1]).level == INFO
    assert analyze(BENIGN[5]).level == INFO  # "echallan" inside the real link is not a lure


# --- SMS in Hindi, Hinglish and Tamil ------------------------------------

# (sms, lang, fact ids that must fire)
INDIC_SCAMS = [
    ("Priya upbhokta, aapka bijli connection aaj raat 9:30 baje kat jayega kyunki pichhle mahine ka bill update nahi "
     "hua hai. Turant bijli adhikari se 9876501234 par sampark karein.", "hi-latn", {"sms.disconnection"}),
    ("Aapka SBI account aaj band ho jayega. KYC turant update karein: http://sbi-kyc-update.in/verify",
     "hi-latn", {"sms.account_blocked", "sms.kyc", "sms.lure_with_link"}),
    ("Sir main ICICI customer care se bol raha hoon. Aapke number par jo OTP aaya hai woh mujhe batao, refund ho jayega.",
     "hi-latn", {"sms.asks_otp"}),
    ("Aapke vahan ka challan Rs.500 pending hai. Aaj hi bharein warna court case hoga: https://echallan-pay.top/pay",
     "hi-latn", {"sms.echallan", "sms.lure_with_link"}),
    ("Refund ke liye AnyDesk app download karein aur 9 digit code batayein.",
     "hi-latn", {"sms.remote_app", "sms.install_app"}),
    ("प्रिय उपभोक्ता, आपका बिजली कनेक्शन आज रात 9:30 बजे काट दिया जाएगा क्योंकि पिछले महीने का बिल अपडेट नहीं हुआ है। "
     "तुरंत बिजली अधिकारी 9876501234 से संपर्क करें।", "hi", {"sms.disconnection"}),
    ("प्रिय ग्राहक, आपका केवाईसी अधूरा है, आपका खाता आज बंद हो जाएगा। अभी अपडेट करें: http://sbi-kyc.in/update",
     "hi", {"sms.kyc", "sms.account_blocked", "sms.lure_with_link"}),
    ("बधाई हो! आपने 7,850 रिवॉर्ड पॉइंट जीते हैं। आज ही रिडीम करें: https://bit.ly/hdfc-rwd",
     "hi", {"sms.reward", "sms.lure_with_link"}),
    ("आपके नंबर पर आया ओटीपी हमें बताएं, तभी रिफंड मिलेगा।", "hi", {"sms.asks_otp"}),
    ("आपके वाहन पर ई-चालान बकाया है। जुर्माना भरने के लिए यह ऐप डाउनलोड करें: https://echallan-app.xyz/app.apk",
     "hi", {"sms.echallan", "sms.install_app", "sms.lure_with_link"}),
    ("அன்புள்ள நுகர்வோரே, உங்கள் முந்தைய மாத பில் புதுப்பிக்கப்படாததால் இன்று இரவு 9:30 மணிக்கு உங்கள் மின் இணைப்பு "
     "துண்டிக்கப்படும். உடனே மின்வாரிய அலுவலரை 9876501234 இல் தொடர்பு கொள்ளவும்.", "ta", {"sms.disconnection"}),
    ("உங்கள் வங்கி கணக்கு இன்று முடக்கப்படும். உடனே KYC புதுப்பிக்கவும்: http://sbi-kyc-update.in/verify",
     "ta", {"sms.account_blocked", "sms.kyc", "sms.lure_with_link"}),
    ("வாழ்த்துக்கள்! நீங்கள் ₹25,000 பரிசு வென்றுள்ளீர்கள். பெற இங்கே கிளிக் செய்யவும்: https://bit.ly/win-prize",
     "ta", {"sms.reward", "sms.lure_with_link"}),
    ("உங்கள் மொபைலுக்கு வந்த OTP ஐ எங்களிடம் சொல்லுங்கள், பணம் திரும்ப வரும்.", "ta", {"sms.asks_otp"}),
    ("பணம் திரும்பப் பெற AnyDesk செயலியை பதிவிறக்கம் செய்யவும்.", "ta", {"sms.remote_app", "sms.install_app"}),
]


@pytest.mark.parametrize("sms, lang, expected", INDIC_SCAMS)
def test_indic_scam_sms_fires_same_lures(sms, lang, expected):
    result = analyze(sms)
    assert result.level >= CAUTION
    assert expected <= ids(result)
    assert {f.evidence["lang"] for f in result.facts if f.id.startswith("sms.")} == {lang}


def test_indic_otp_request_is_danger():
    for sms, _, expected in INDIC_SCAMS:
        if "sms.asks_otp" in expected:
            assert analyze(sms).level == DANGER


# "do not share" warnings in each language must not count as asking for the OTP.
INDIC_BENIGN = [
    ("482913 aapka HDFC Bank card XX1234 par Rs.1,250 ke txn ka OTP hai. Yeh OTP kisi ko na batayein. -HDFC Bank",
     "hi-latn"),
    ("Apna OTP, PIN ya CVV kisi ke saath share na karein. Bank kabhi nahi poochta. -SBI", "hi-latn"),
    ("Aapka Amazon order aaj deliver hoga. Track karein: https://amzn.in/d/8xkP2Qa", "hi-latn"),
    ("482913 आपका ओटीपी है, HDFC बैंक कार्ड XX1234 पर Rs.1,250 के लेनदेन के लिए। इसे किसी के साथ साझा न करें। -HDFC बैंक",
     "hi"),
    ("अपना ओटीपी किसी को न बताएं। बैंक कभी ओटीपी नहीं मांगता। -SBI", "hi"),
    ("आपका ऑर्डर आज शाम 7 बजे तक डिलीवर हो जाएगा। Delhivery", "hi"),
    ("482913 என்பது HDFC வங்கி அட்டை XX1234 இல் Rs.1,250 பரிவர்த்தனைக்கான OTP. இந்த OTP ஐ யாருடனும் பகிர வேண்டாம். -HDFC வங்கி",
     "ta"),
    ("உங்கள் OTP ஐ யாருடனும் பகிர்ந்து கொள்ளக் கூடாது. வங்கி ஒருபோதும் கேட்காது. -SBI", "ta"),
    ("உங்கள் Amazon ஆர்டர் இன்று டெலிவரி செய்யப்படும். கண்காணிக்க: https://amzn.in/d/8xkP2Qa", "ta"),
]


@pytest.mark.parametrize("sms, lang", INDIC_BENIGN)
def test_indic_benign_sms_is_not_danger(sms, lang):
    result = analyze(sms)
    assert result.level <= CAUTION
    assert "sms.asks_otp" not in ids(result)


def test_negation_only_guards_its_own_lure():
    # a warning line does not hide a real request later in the same message
    assert "sms.asks_otp" in ids(analyze("OTP kisi ko na batayein. Lekin refund ke liye OTP mujhe batao."))


def test_engine_runs_without_opencv():
    # the browser app (Pyodide) has no OpenCV; only decode_qr may need it
    code = ("import sys; sys.modules['cv2'] = None\n"
            "import kavach\n"
            "assert kavach.analyze('upi://pay?pa=a@ybl&pn=X&am=10').level == kavach.Severity.DANGER\n"
            "assert kavach.analyze_qr_text('http://bit.ly/x').level == kavach.Severity.CAUTION\n")
    subprocess.run([sys.executable, "-c", code], check=True)


# --- false-alarm regressions (Dec 12) --------------------------------------
# The first five are the reported messages. The eight CAUTION ones are written by us to match the reported cases:
# text alone cannot tell them from a scam, so they stay CAUTION but must point to the official app or website.

CHECK_OFFICIAL = "official app or website, not via the link or number in the SMS"

REGRESSIONS = [
    ("Your Amazon order will be delivered today. Share the OTP sent on SMS with the delivery agent to receive your "
     "parcel.", CAUTION, "sms.delivery_otp"),
    ("आपका पार्सल आज डिलीवर होगा। डिलीवरी एजेंट को ओटीपी बताएं और पार्सल लें।", CAUTION, "sms.delivery_otp"),
    ("Enter the OTP sent to your mobile on the payment page to complete your IRCTC txn. Do not share it with anyone.",
     INFO, None),
    ("Order tracking ke liye hamara app download karein: https://play.google.com/store/apps/details?id=com.example",
     CAUTION, "sms.install_app"),
    ("OTP bataein jaldi warna account band", DANGER, "sms.asks_otp"),
    ("Dear Cardholder, cashback of Rs.500 has been credited to your SBI Card ending 1234. -SBI Card", CAUTION,
     "sms.reward"),
    ("Dear Customer, your PAN has been updated in our records for A/c XX5678. -HDFC Bank", CAUTION, "sms.kyc"),
    ("Dear Customer, KYC of your PNB account is pending. Please complete it through PNB netbanking. -PNB", CAUTION,
     "sms.kyc"),
    ("Delhi Traffic Police: an e-challan of Rs.500 has been issued for vehicle DL3CAB1234. Pay at "
     "https://echallan.parivahan.gov.in", CAUTION, "sms.echallan"),
    ("Dear Consumer, your Tata Power electricity supply will be disconnected on 15-12-2026 as your bill of Rs.2,340 "
     "is overdue. Please pay to avoid disconnection. -Tata Power", CAUTION, "sms.disconnection"),
    ("आपका कार्ड ब्लॉक कर दिया गया है। अधिक जानकारी के लिए 1800 1234 पर कॉल करें।", CAUTION, "sms.account_blocked"),
    ("Maintenance kaam ke kaaran kal subah 10 se 2 baje tak light band rahegi. -Bijli Vibhag", CAUTION,
     "sms.disconnection"),
    ("உங்கள் ஆதார் விவரங்கள் வெற்றிகரமாக புதுப்பிக்கப்பட்டன. -UIDAI", CAUTION, "sms.kyc"),
]


@pytest.mark.parametrize("sms, level, fact_id", REGRESSIONS)
def test_false_alarm_regressions(sms, level, fact_id):
    result = analyze(sms)
    assert result.level == level
    if fact_id:
        assert fact_id in ids(result)
    if level == CAUTION and fact_id not in {"sms.install_app", "sms.delivery_otp"}:  # own wording, tested below
        assert any(CHECK_OFFICIAL in f.text for f in result.facts if f.id == fact_id)


def test_delivery_otp_wording():
    fact = next(f for f in analyze(REGRESSIONS[0][0]).facts if f.id == "sms.delivery_otp")
    assert "in person" in fact.text and "never" in fact.text
    assert "sms.asks_otp" not in ids(analyze(REGRESSIONS[0][0]))


def test_lure_does_not_match_across_sentences():
    # "share" ends one sentence and "PIN" starts the next; they are not one request
    assert "sms.asks_otp" not in ids(analyze("Please share. PIN code of your area is needed for delivery."))


def test_delivery_otp_on_a_call_is_still_danger():
    # written by us: the courier-scam version of the doorstep OTP
    assert analyze("Courier: share OTP on call with our delivery agent 9876543210 to reschedule").level == DANGER


# --- region packs ----------------------------------------------------------
# All packs run on every message. "quoted" messages are copied from the official source named next to them (see
# docs/packs/<code>.md); everything marked "ours" was written by us to look like what those sources describe.

# (message, expected level, fact id that must fire, lang of the sms facts)
PACK_SCAMS = {
    "us": [
        # quoted: FBI IC3 PSA I-041224-PSA
        ("(State Toll Service Name): We've noticed an outstanding toll amount of $12.51 on your record. To avoid a late "
         "fee of $50.00, visit https://myturnpiketollservices.com to settle your balance.", DANGER, "sms.toll", "en"),
        # quoted: FTC consumer alert, Sept 2020 (the link in it was blurred)
        ("Thomas, we came across a parcel from March pending for you. Kindly claim ownership and schedule for deliver "
         "here:", CAUTION, "sms.parcel_fee", "en"),
        # ours: USPS redelivery fee (USPIS and FTC describe it)
        ("USPS: Your package could not be delivered due to an incomplete address. Pay the $1.99 redelivery fee at "
         "https://usps-redelivery.top/track", DANGER, "sms.parcel_fee", "en"),
        # ours: IRS refund text (the IRS does not start contact by text)
        ("IRS: You are eligible for a tax refund of $1,240. Verify your details at https://irs-refund-gov.com/claim",
         DANGER, "sms.tax_refund", "en"),
        # ours: fake fraud alert (FTC top text scams 2024)
        ("Chase Alert: suspicious activity detected on your account. Call 1-888-555-0142 now to verify.", CAUTION,
         "sms.account_blocked", "en"),
        # ours: task job (FTC top text scams 2024)
        ("Hi! We are hiring remote workers. Earn $300 a day rating products from home. Reply YES to learn more.",
         CAUTION, "sms.job_offer", "en"),
    ],
    "gb": [
        # quoted: Royal Mail "Spot the scam" examples
        ("Your item intended to arrive tomorrow is now returned to our local facility. Visit [website] by [date]",
         CAUTION, "sms.parcel_fee", "en"),
        ("Your item is at our warehouse, where it will be held until [date]. Visit [website].", CAUTION,
         "sms.parcel_fee", "en"),
        ("As you may be aware, your package has now reached the customs office and requires customs duty payment to "
         "proceed with the delivery process.", DANGER, "sms.parcel_fee", "en"),
        # quoted: PSNI "WhatsApp family impersonation scam"
        ("Mum I've changed number from provider this is my new number you can delete my old number ok xx", CAUTION,
         "sms.new_number", "en"),
        ("Could you please help me with paying an invoice my account is blocked so I can't transfer anything", CAUTION,
         "sms.account_blocked", "en"),
        # ours: HMRC refund text (HMRC never sends refund news by text)
        ("HMRC: You are due a tax refund of £326.40. Claim it now at https://hmrc-refund.uk-gov.help/claim", DANGER,
         "sms.tax_refund", "en"),
    ],
    "br": [
        # ours, all five, from the Febraban and Receita Federal descriptions in docs/packs/br.md
        ("Oi, fiz um Pix errado pra você de R$ 350. Pode devolver para esta outra chave? 11987654321", CAUTION,
         "sms.sent_by_mistake", "pt"),
        ("Olá, aqui é do atendimento da loja. Para confirmar seu cadastro, me passa o código de 6 dígitos que chegou "
         "por SMS.", DANGER, "sms.asks_otp", "pt"),
        ("Correios: sua encomenda foi taxada. Pague a taxa de importação de R$ 39,90 em "
         "https://correios-rastreio.top/pagar", DANGER, "sms.parcel_fee", "pt"),
        ("Banco Itaú: identificamos uma compra suspeita e sua conta foi bloqueada. Ligue para 0800 000 1234.", CAUTION,
         "sms.account_blocked", "pt"),
        ("Receita Federal: você tem uma restituição de R$ 1.280,00 disponível. Acesse https://receita-restituicao.com/cpf",
         DANGER, "sms.tax_refund", "pt"),
    ],
    "es": [
        # quoted: INCIBE avisos and its smishing page
        ("CORREOS, Estimado cliente, su paquete no se ha podido entregar el 07/06 porque no se han pagado las tasas de "
         "aduana (2.64€), Siga las instrucciones :", CAUTION, "sms.parcel_fee", "es"),
        ("La entrega de su paquete ha sido suspendida debido a que falta el número de la calle", CAUTION,
         "sms.parcel_fee", "es"),
        ("DGT: Último recordatorio antes del aumento de su multa pendiente de pago.", CAUTION, "sms.echallan", "es"),
        ("Tienes un reembolso de impuestos de (xx,xx €). Verifica los datos en la web", CAUTION, "sms.tax_refund",
         "es"),
        ("Hola Mama, mi telefono se ha roto, este es mi nuevo número, enviame un mensaje por WhatsApp en cuanto puedas.",
         CAUTION, "sms.new_number", "es"),
        ("A partir del [dd/mm/aaaa] No puedes utilizar su Tarjeta. Tienes que activar el nuevo sistema de seguridad",
         CAUTION, "sms.account_blocked", "es"),
        # ours: the same customs-fee lure with a link
        ("Correos: su envío está retenido. Pague 1,99 € de tasas de aduana en https://correos-envios.top/pago", DANGER,
         "sms.parcel_fee", "es"),
    ],
}

# ours, all of them: ordinary messages from each country
PACK_BENIGN = {
    "us": [
        "USPS: Your item was delivered in or at the mailbox at 2:14 pm on December 12 in AUSTIN, TX 78701.",
        "Your Venmo verification code is 482913. Don't share it with anyone.",
        "Walgreens: Your prescription is ready for pickup at 123 Main St. Reply STOP to opt out.",
        "Reminder: your dentist appointment is tomorrow at 10:30 AM. Reply C to confirm.",
    ],
    "gb": [
        "Royal Mail: your parcel from ASOS will be delivered today between 10:15 and 11:15.",
        "NHS: Your appointment at St Thomas' Hospital is on 15/01 at 09:40. To cancel call 020 7188 7188.",
        "Hi Mum, running late, home by 7. Can you put the oven on?",
        "Your Tesco order is confirmed for delivery on Saturday 13 Dec, 8am-9am. See tesco.com for details.",
    ],
    "br": [
        "Seu código de verificação do Nubank é 482913. Não compartilhe este código com ninguém.",
        "Correios: Objeto AB123456789BR saiu para entrega ao destinatário.",
        "Você recebeu um Pix de R$ 50,00 de MARIA SILVA. Banco do Brasil",
        "Oi mãe, cheguei bem. Te ligo mais tarde.",
    ],
    "es": [
        "Correos: Tu envío PQ4B2C0123456 se entregará hoy. Consulta el seguimiento en correos.es",
        "Tu código de verificación de BBVA es 482913. No lo compartas con nadie.",
        "Hola mamá, llego a las 9, guárdame cena.",
        "Su cita en el centro de salud es el 15/01 a las 10:30.",
    ],
}


@pytest.mark.parametrize("sms, level, fact_id, lang",
                         [case for cases in PACK_SCAMS.values() for case in cases])
def test_pack_scams(sms, level, fact_id, lang):
    result = analyze(sms)
    assert result.level == level
    assert fact_id in ids(result)
    assert {f.evidence["lang"] for f in result.facts if f.id.startswith("sms.")} == {lang}


@pytest.mark.parametrize("sms", [sms for cases in PACK_BENIGN.values() for sms in cases])
def test_pack_benign_is_info(sms):
    result = analyze(sms)
    assert result.level == INFO, [f.text for f in result.facts]


@pytest.mark.parametrize("url", ["https://www.usps.com/", "https://www.gov.uk/check-tax", "https://www.correios.com.br/",
                                 "https://sede.agenciatributaria.gob.es/", "https://banco.santander.cl/",
                                 "https://play.google.com/store/apps/details?id=com.example"])
def test_pack_official_links(url):
    assert [f.id for f in analyze_url(url)] == ["link.official"]


@pytest.mark.parametrize("url, fact_id", [
    ("https://usps.com-redelivery.top/", "link.lookalike"),
    ("https://royalmaii.com/fee", "link.lookalike"),
    ("https://correios.com.br.taxa-liberacao.top/", "link.lookalike"),
    ("https://hmrc-refund.uk-gov.help/claim", "link.brand_name"),
])
def test_pack_bad_links(url, fact_id):
    assert fact_id in {f.id for f in analyze_url(url)}


@pytest.mark.parametrize("url", ["https://theirs.com", "https://pixabay.com", "https://groups.com"])
def test_short_brand_needs_whole_label(url):
    # "irs" inside "theirs", "ups.com" inside "groups.com" are not brand use
    assert analyze_url(url) == []


# --- rough edges (Dec 13) --------------------------------------------------

def test_huge_amount_is_bad_not_a_crash():
    assert "upi.bad_amount" in ids(analyze("upi://pay?pa=a@ybl&pn=A&am=1e400"))


def test_long_message_ending_in_image_name():
    # Python 3.12's Path.is_file raised "File name too long" here
    assert analyze("a" * 300 + ".jpg").level == INFO


@pytest.mark.parametrize("text", ["otp " * 16000, "delivery agent " * 16000, "a." * 16000,
                                  "http://" + "a" * 100000 + ".com"])
def test_long_input_is_fast(text):
    # each of these took from 20 seconds to minutes before the regex and edit-distance caps
    import time
    start = time.monotonic()
    analyze(text)
    assert time.monotonic() - start < 5


@pytest.mark.parametrize("arg, message", [("   ", "Nothing to check"), ("missing-qr.png", "no such image file")])
def test_cli_rejects_empty_input_and_missing_image(arg, message):
    run = subprocess.run([sys.executable, "-m", "kavach", arg], capture_output=True, text=True)
    assert run.returncode == 1 and message in run.stderr


def test_cli_still_checks_a_link_ending_in_png():
    run = subprocess.run([sys.executable, "-m", "kavach", "bit.ly/x.png"], capture_output=True, text=True)
    assert run.returncode == 0 and "short-link" in run.stdout


# Ways to slip past the checks, each one seen to work before it was fixed.
@pytest.mark.parametrize("text", [
    "Your SBI account is blocked. Update at https://evil.com\\@sbi.co.in",       # browsers read \ as /, so this opens evil.com
    "https://sbi.co.in@evil.com/login",                                         # everything before @ is ignored
    "Verify your account at https://sb\u0456.com",                              # Cyrillic i
    "Verify at b\u0430rclays.com",                                              # Cyrillic a, no https://
    "Visit sbi.co.in\u3002example.com/login",                                   # browsers read the ideographic full stop as a dot
    "Do not delay, share your OTP with our executive now.",
    "Don't forget to share the OTP with our agent",
    "Share your O\u200bTP now",                                                  # invisible space inside the word
    "Share your \U0001d40e\U0001d413\U0001d40f now",                             # "OTP" in maths letters
    "Refund approved! Open upi://pay?pa=scam@ybl&pn=SBI%20Refund&am=5000 to receive your money.",
])
def test_evasion_is_danger(text):
    v = analyze(text)
    assert v.level == Severity.DANGER, v
    assert not any(f.id == "link.official" for f in v.facts)


@pytest.mark.parametrize("text", ["http://[a", "Look: https://[x]y/", "upi://[a", "upi://pay?pa=x@y&am=%ZZ"])
def test_broken_links_do_not_crash(text):
    analyze(text)


def test_backslash_does_not_make_a_site_official():
    assert "link.official" not in ids(analyze("https://evil.com\\.sbi.co.in/login"))


def test_a_repeated_upi_field_is_not_trusted():
    for q in ("am=&am=50000", "am=1&am=50000"):
        assert [f.id for f in analyze("upi://pay?pa=scam@ybl&pn=Shop&" + q).facts] == ["upi.malformed"]


@pytest.mark.parametrize("text", [
    "https://usbank.com", "https://tdbank.com", "https://sbi.co.in./login", "Never share your OTP with anyone.",
    "We will never call, text or email you to share your OTP.", "Do not click on links or share your OTP.",
])
def test_ordinary_text_is_not_danger(text):
    assert analyze(text).level != Severity.DANGER


@pytest.mark.parametrize("sms", ["Your password reset is pending. Enter OTP: 8541. Never share with others. Valid for 15 min only.",
                                 "To complete registration, enter OTP: 1359. This code expires in 2 minutes only, do not share with anyone.",
                                 "SBI: Update your phone number with OTP 5432. Limited time, do not share."])
def test_a_text_that_brings_you_a_code_is_fine(sms):
    assert analyze(sms).level == INFO


@pytest.mark.parametrize("sms", ["You will get OTP 5512 now, send the OTP to me on WhatsApp", "Share OTP 4412 with our agent on call to stop the block",
                                 "Enter OTP 1234 at http://sbi-verify.top/x"])
def test_a_text_that_wants_the_code_is_not(sms):
    assert analyze(sms).level == DANGER


def test_scams_without_any_known_lure_are_caught_by_their_wording():
    got = analyze("We attempted to reach you regarding your vehicle's extended warranty. Final notice, act now to claim your benefits, visit http://claim-now.top")
    fact = next(f for f in got.facts if f.id.startswith("sms.reads_"))
    assert "'" in fact.text and fact.evidence["words"]


@pytest.mark.parametrize("sms", ["INR 3,930.95 spent on ICICI Bank Card XX4192 on 12-Jun-23 at AZUKII BISTRO. Avl Lmt: INR 1,12,528.47.",
                                 "Your order is out for delivery and will reach you by 6 pm today.", "are we still on for lunch tomorrow? i can pick you up at 1", "ok"])
def test_everyday_texts_stay_quiet(sms):
    assert analyze(sms).level == INFO


def test_the_web_app_loads_every_engine_file():
    from pathlib import Path
    root = Path(__file__).resolve().parent.parent
    for page in ("web/app.js", "web/sw.js"):
        listed = (root / page).read_text()
        assert all(f'"{f.stem}"' in listed for f in (root / "kavach").glob("*.py") if f.stem != "__main__")
