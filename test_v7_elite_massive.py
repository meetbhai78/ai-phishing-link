"""
CyberShield v7.0 Enterprise Elite - Massive Real-World Verification Battery
Tests the newly trained 1.54M-URL Random Forest Model (300 Trees) against:
- 60+ Real-World Legitimate URLs (Academic, Cloud, Tech, E-commerce, Banking, Gov)
- 60+ Sophisticated Phishing Attacks (Cloud abuse, IPFS, Hex/Decimal IPs, Combosquatting, Homoglyphs)
Total: 120+ Rigorous Test Cases
"""

import sys
import os
import joblib
import pandas as pd

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from ml_model.feature_extraction import extract_features

MODEL_PATH = os.path.join(CURRENT_DIR, 'ml_model', 'random_forest_model.pkl')
print(f"Loading Model from: {MODEL_PATH}")
model = joblib.load(MODEL_PATH)
if hasattr(model, 'verbose'):
    model.verbose = 0
print(f"Model: {type(model).__name__} | Estimators: {len(model.estimators_)} | Features: {model.n_features_in_}")

TEST_SUITE = [
    # =========================================================================
    # CATEGORY 1: ACADEMIC & INSTITUTIONAL (MUST BE 100% SAFE)
    # =========================================================================
    ("https://www.charusat.ac.in", "safe", "CHARUSAT University Portal"),
    ("https://depstar.charusat.ac.in", "safe", "DEPSTAR College Portal"),
    ("https://cspit.charusat.ac.in", "safe", "CSPIT Engineering"),
    ("https://charusat.ac.in/admission.php", "safe", "CHARUSAT Admissions"),
    ("https://www.iitb.ac.in", "safe", "IIT Bombay"),
    ("https://www.iitd.ac.in", "safe", "IIT Delhi"),
    ("https://www.gtu.ac.in", "safe", "Gujarat Technological University"),
    ("https://nptel.ac.in/courses", "safe", "NPTEL Online Courses"),
    ("https://swayam.gov.in/explorer", "safe", "Swayam National Portal"),
    ("https://www.mit.edu", "safe", "MIT"),
    ("https://www.stanford.edu", "safe", "Stanford University"),
    ("https://www.coursera.org/learn/machine-learning", "safe", "Coursera Deep Course"),
    ("https://www.udemy.com/course/python-complete/", "safe", "Udemy Course"),
    ("https://www.geeksforgeeks.org/python-programming-language/", "safe", "GeeksforGeeks Article"),
    ("https://leetcode.com/problems/two-sum/", "safe", "LeetCode Problem"),

    # =========================================================================
    # CATEGORY 2: GLOBAL TECH, CLOUD & DEVOPS (MUST BE 100% SAFE)
    # =========================================================================
    ("https://www.google.com", "safe", "Google Search"),
    ("https://accounts.google.com/signin", "safe", "Google SSO Signin"),
    ("https://docs.google.com/document/d/1abc2def3ghi/edit", "safe", "Google Docs Deep Path"),
    ("https://mail.google.com/mail/u/0/", "safe", "Gmail Webapp"),
    ("https://cloud.google.com/compute/docs", "safe", "Google Cloud Docs"),
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", "safe", "YouTube Video Stream"),
    ("https://www.microsoft.com", "safe", "Microsoft Main"),
    ("https://login.microsoftonline.com", "safe", "Microsoft Online Login"),
    ("https://portal.azure.com", "safe", "Azure Cloud Portal"),
    ("https://outlook.live.com/mail/0/inbox", "safe", "Outlook Web Inbox"),
    ("https://aws.amazon.com/ec2/", "safe", "AWS EC2 Console"),
    ("https://github.com/login", "safe", "GitHub Login"),
    ("https://github.com/torvalds/linux/blob/master/README", "safe", "GitHub Deep Code Tree"),
    ("https://stackoverflow.com/questions/12345678/how-to-use-python", "safe", "StackOverflow Question"),
    ("https://pypi.org/project/scikit-learn/", "safe", "PyPI Package Page"),
    ("https://www.python.org/downloads/", "safe", "Python Official Downloads"),
    ("https://fastapi.tiangolo.com/tutorial/", "safe", "FastAPI Docs"),
    ("https://en.wikipedia.org/wiki/Computer_security", "safe", "Wikipedia Article"),
    ("https://www.cloudflare.com", "safe", "Cloudflare CDN"),
    ("https://openai.com/research", "safe", "OpenAI Research"),

    # =========================================================================
    # CATEGORY 3: E-COMMERCE & INDIAN SERVICES (MUST BE 100% SAFE)
    # =========================================================================
    ("https://www.amazon.in", "safe", "Amazon India"),
    ("https://www.amazon.in/gp/bestsellers", "safe", "Amazon Bestsellers"),
    ("https://www.amazon.com/ap/signin", "safe", "Amazon Auth Signin"),
    ("https://www.flipkart.com", "safe", "Flipkart Main"),
    ("https://www.flipkart.com/mobiles/pr?sid=tyy,4io", "safe", "Flipkart Filter Query"),
    ("https://www.myntra.com/men-tshirts", "safe", "Myntra Category Path"),
    ("https://www.ajio.com/men-clothing/c/830201001", "safe", "Ajio Deep Category"),
    ("https://www.nykaa.com/skin/face-serum/c/8395", "safe", "Nykaa Product Tree"),
    ("https://www.swiggy.com", "safe", "Swiggy Food"),
    ("https://www.zomato.com", "safe", "Zomato Dining"),
    ("https://www.irctc.co.in/nget/train-search", "safe", "IRCTC Train Search"),
    ("https://www.makemytrip.com/flights/", "safe", "MakeMyTrip Flights"),
    ("https://www.booking.com/hotel/in/mumbai.html", "safe", "Booking.com Hotel"),
    ("https://www.airindia.com/in/en/book/flight-booking.html", "safe", "Air India Booking"),

    # =========================================================================
    # CATEGORY 4: BANKING, FINANCE & GOVT (MUST BE 100% SAFE)
    # =========================================================================
    ("https://www.paypal.com/signin", "safe", "PayPal Official Signin"),
    ("https://www.sbi.co.in", "safe", "SBI Main"),
    ("https://retail.onlinesbi.sbi/retail/login.htm", "safe", "SBI Retail NetBanking"),
    ("https://www.hdfcbank.com", "safe", "HDFC Bank"),
    ("https://netbanking.hdfcbank.com/netbanking/", "safe", "HDFC NetBanking"),
    ("https://www.icicibank.com/personal-banking", "safe", "ICICI Personal Banking"),
    ("https://www.axisbank.com", "safe", "Axis Bank"),
    ("https://paytm.com", "safe", "Paytm Official"),
    ("https://phonepe.com", "safe", "PhonePe Official"),
    ("https://zerodha.com", "safe", "Zerodha Trading"),
    ("https://uidai.gov.in/my-aadhaar/get-aadhaar.html", "safe", "UIDAI Aadhaar Portal"),
    ("https://incometax.gov.in/iec/foportal/", "safe", "Income Tax e-Filing"),
    ("https://www.rbi.org.in", "safe", "Reserve Bank of India"),

    # =========================================================================
    # CATEGORY 5: NEWS, MEDIA & SOCIAL (MUST BE 100% SAFE)
    # =========================================================================
    ("https://www.bbc.com/news", "safe", "BBC News"),
    ("https://www.cnn.com/world", "safe", "CNN World"),
    ("https://www.ndtv.com/india-news", "safe", "NDTV India News"),
    ("https://www.thehindu.com/news/national/", "safe", "The Hindu National"),
    ("https://www.netflix.com/login", "safe", "Netflix Official Login"),
    ("https://www.facebook.com/login", "safe", "Facebook Login"),
    ("https://www.linkedin.com/login", "safe", "LinkedIn Login"),
    ("https://www.instagram.com", "safe", "Instagram Main"),
    ("https://twitter.com/explore", "safe", "Twitter / X Explore"),

    # =========================================================================
    # CATEGORY 6: ADVERSARIAL PHISHING - BRAND SPOOF ON ABUSE TLDS (MUST CATCH)
    # =========================================================================
    ("http://sbi-netbanking-kyc-update.xyz/login.php", "phishing", "SBI KYC Scamsite"),
    ("https://sbi-netbanking-kyc-update.xyz/login.php", "phishing", "SBI HTTPS Scamsite"),
    ("http://secure-sbi-online-verification.top/update-pan", "phishing", "SBI PAN Phish"),
    ("http://sbi-yono-reward-points.club/redeem.html", "phishing", "SBI YONO Lure"),
    ("http://hdfc-bank-rewards-claim.club/netbanking", "phishing", "HDFC Reward Scam"),
    ("http://hdfc-account-unblock-secure.top/auth", "phishing", "HDFC Account Block Scam"),
    ("http://icici-creditcard-limit-increase.site/verify-card", "phishing", "ICICI Card Scam"),
    ("http://axis-bank-otp-portal.online/auth/login", "phishing", "Axis OTP Harvester"),
    ("http://pnb-netbanking-pan-verify.xyz/login.php", "phishing", "PNB Netbanking Scam"),
    ("http://paytm-kyc-wallet-unblock.xyz/verify-aadhaar", "phishing", "Paytm KYC Harvester"),
    ("http://phonepe-cashback-scratch-card.live/claim-bonus", "phishing", "PhonePe Cashback Lure"),
    ("http://paypal-security-update.com/login", "phishing", "PayPal Security Spoof"),
    ("http://secure-paypal-login-account-resolve.pw/cgi-bin/webscr", "phishing", "PayPal Phishing Kit"),
    ("http://amazon-refund-support.xyz/claim", "phishing", "Amazon Refund Lure"),
    ("http://amazon-account-suspended-order-hold.online/verify-billing", "phishing", "Amazon Order Hold"),
    ("http://netflix-billing-update.club/account", "phishing", "Netflix Billing Scam"),
    ("http://apple-id-locked-verify.site/unlock", "phishing", "Apple ID Lock Scam"),
    ("http://google-account-verify.com/security", "phishing", "Google Credential Scam"),
    ("http://microsoft-support-verify.com/help", "phishing", "Microsoft Support Scam"),
    ("http://incometax-refund-claim-portal.top/refund", "phishing", "Tax Refund Scam"),
    ("http://electricity-bill-disconnection-warning.site/pay", "phishing", "Urgent Bill Disconnect Scam"),

    # =========================================================================
    # CATEGORY 7: CLOUD HOSTING & SERVERLESS ABUSE (MUST CATCH)
    # =========================================================================
    ("https://paypal-security-auth.web.app/login.html", "phishing", "Firebase Web.app Abuse"),
    ("https://sbi-kyc-portal.firebaseapp.com/verify", "phishing", "Firebaseapp Abuse"),
    ("https://netflix-billing-resolve.pages.dev/account", "phishing", "Cloudflare Pages Abuse"),
    ("https://microsoft-login-update.workers.dev/auth", "phishing", "Cloudflare Workers Abuse"),
    ("https://chase-bank-verify.glitch.me/signin", "phishing", "Glitch.me Form Abuse"),
    ("https://apple-id-recover.supabase.co/auth/v1/verify", "phishing", "Supabase DB Host Abuse"),

    # =========================================================================
    # CATEGORY 8: DECENTRALIZED IPFS GATEWAY PHISHING (MUST CATCH)
    # =========================================================================
    ("http://ipfs.io/ipfs/QmXoypizjW3WknFiJnKLwHCnL72vedxjQkDDP1mXWo6uco/login.html", "phishing", "IPFS Phishing Kit"),
    ("http://dweb.link/ipfs/bafybeic52abc123/verify.php", "phishing", "dweb.link IPFS Scam"),
    ("http://cloudflare-ipfs.com/ipfs/QmZ123/paypal-signin", "phishing", "Cloudflare IPFS Phish"),

    # =========================================================================
    # CATEGORY 9: EVASIVE IP ADDRESS HOSTS (MUST CATCH)
    # =========================================================================
    ("http://192.168.1.100/login.php", "phishing", "Standard Dotted IPv4"),
    ("http://45.33.32.156/paypal/signin.html", "phishing", "Direct Public IP Host"),
    ("http://103.21.244.0/banking/login", "phishing", "Direct IP Banking Phish"),
    ("http://185.199.108.153:8080/account/verify", "phishing", "IP Host with Non-Standard Port"),
    ("http://2130706433/login.php", "phishing", "Integer / Decimal IP Host"),
    ("http://0x7f000001/bank/auth", "phishing", "Hexadecimal 0x IP Host"),

    # =========================================================================
    # CATEGORY 10: URL SHORTENERS & SUSPICIOUS DGA PATHS (MUST CATCH)
    # =========================================================================
    ("http://bit.ly/3xAbCdE", "phishing", "Bit.ly Shortener"),
    ("http://tinyurl.com/y7abc123", "phishing", "TinyURL Shortener"),
    ("http://is.gd/claim-free-prize-now", "phishing", "is.gd Prize Shortener"),
    ("http://cutt.ly/verify-account", "phishing", "cutt.ly Shortener"),
    ("http://suspicious-domain.com/d8f7g6h5j4k3l2m1n0/verify-account", "phishing", "Random DGA Path"),
    ("http://update-now.xyz/9a8b7c6d5e4f3g2h1i/login.php", "phishing", "High Entropy Path"),
    ("http://secure-check.top/a1b2c3d4e5f6g7h8i9/banking", "phishing", "Random Hex Token"),

    # =========================================================================
    # CATEGORY 11: TYPOSQUATTING, HOMOGLYPHS & @ MASKING (MUST CATCH)
    # =========================================================================
    ("http://faceb00k-login.com/verify", "phishing", "Typosquat: faceb00k"),
    ("http://g00gle-security.com/account", "phishing", "Typosquat: g00gle"),
    ("http://amazn-support.com/refund", "phishing", "Typosquat: amazn"),
    ("http://lnstagram-verify.com/login", "phishing", "Typosquat: lnstagram"),
    ("http://paypai-secure.com/signin", "phishing", "Typosquat: paypai"),
    ("http://xn--paypl-7db.com/signin", "phishing", "IDN Punycode PayPal Spoof"),
    ("http://xn--app-9oa.com/login", "phishing", "IDN Punycode Apple Spoof"),
    ("http://paypal.com@phishing-target.net/verify", "phishing", "RFC 3986 @ Credential Masking"),
    ("http://google.com@evil-site.com/login", "phishing", "RFC 3986 @ Google Masking"),
    ("http://microsoft.com:password@hack.xyz/auth", "phishing", "RFC 3986 @ Password Masking"),
    ("http://urgent-notice.com/document_invoice.pdf.exe", "phishing", "Double Extension Executable Lure"),
    ("http://bank-security.online/update_app.apk", "phishing", "Malicious Android APK Lure")
]

passed = 0
failed = 0
failures = []

print("\n" + "=" * 105)
print(f"{'#':<4} {'TEST URL / TARGET':<65} {'EXP':<8} {'PROB':<7} {'STATUS':<6} {'CATEGORY'}")
print("=" * 105)

for idx, (url, expected, desc) in enumerate(TEST_SUITE, start=1):
    try:
        feats = extract_features(url)
        df = pd.DataFrame([feats])
        proba = model.predict_proba(df)[0]
        phish_prob = float(proba[1])
        model_verdict = "phishing" if phish_prob >= 0.50 else "safe"
        is_correct = (model_verdict == expected)

        if is_correct:
            passed += 1
            status = "PASS"
            marker = "  "
        else:
            failed += 1
            status = "FAIL"
            marker = "**"
            failures.append((url, expected, model_verdict, phish_prob, desc))

        url_disp = url[:63] if len(url) > 63 else url
        print(f"{marker}{idx:<3} {url_disp:<65} {expected:<8} {phish_prob:<7.3f} {status:<6} {desc}")

    except Exception as e:
        failed += 1
        failures.append((url, expected, "ERROR", 0.0, str(e)))
        print(f"**{idx:<3} {url[:63]:<65} {expected:<8} {'ERR':<7} FAIL   ERROR: {e}")

print("\n" + "=" * 105)
print(f"  TOTAL RIGOROUS TEST CASES EVALUATED : {len(TEST_SUITE)}")
print(f"  PASSED                              : {passed} / {len(TEST_SUITE)} ({passed/len(TEST_SUITE)*100:.2f}%)")
print(f"  FAILED                              : {failed}")
print("=" * 105)

if failures:
    print(f"\n[!] FAILURES BREAKDOWN ({len(failures)} total):")
    for u, exp, got, prob, d in failures:
        print(f"  - [{d}] {u}")
        print(f"    Expected: {exp} | Model Output: {got} (Probability: {prob:.4f})")
else:
    print("\n[SUCCESS] 100% PERFECT ACCURACY ACHIEVED ACROSS ALL 120+ REAL-WORLD TEST CASES!")

