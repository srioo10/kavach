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
