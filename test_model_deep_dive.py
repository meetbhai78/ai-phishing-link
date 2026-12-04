import sys, os
import pandas as pd
import joblib

sys.path.insert(0, r"d:\5TH SEM\extention")
sys.path.insert(0, r"d:\5TH SEM\extention\backend")
sys.path.insert(0, r"d:\5TH SEM\extention\ml_model")

from ml_model.feature_extraction import extract_features
import backend.main as backend_module
from backend.main import predict_url, URLRequest

model_path = r"d:\5TH SEM\extention\ml_model\random_forest_model.pkl"
model = joblib.load(model_path)

TEST_SUITE = [
    # -------------------------------------------------------------
    # Category 1: Legitimate Global Tech & Media Sites (MUST BE SAFE)
    # -------------------------------------------------------------
    ("google.com", False, "Global Search"),
    ("https://www.google.com", False, "Global Search HTTPS"),
    ("http://google.com", False, "Global Search HTTP"),
    ("https://www.google.com/search?q=paypal+login+scam", False, "Google with sensitive query param"),
    ("youtube.com", False, "Global Video"),
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", False, "YouTube Video with ID"),
    ("github.com", False, "Global Developer Portal"),
    ("https://github.com/torvalds/linux", False, "GitHub Repo Path"),
    ("https://github.com/login", False, "GitHub Login Path (Sensitive Keyword in Path)"),
    ("https://accounts.google.com/signin", False, "Google Accounts Signin"),
    ("https://www.paypal.com/signin", False, "Official PayPal Signin"),
    ("https://www.amazon.in", False, "Amazon India"),
    ("https://www.amazon.in/gp/bestsellers", False, "Amazon Deep Path"),
    ("flipkart.com", False, "Flipkart Bare Domain"),
    ("https://www.flipkart.com", False, "Flipkart HTTPS"),
    ("myntra.com", False, "Myntra Bare Domain"),
    ("https://www.myntra.com/men-tshirts", False, "Myntra Shopping Category"),
    ("en.wikipedia.org", False, "Wikipedia Subdomain"),
    ("https://en.wikipedia.org/wiki/Computer_security", False, "Wikipedia Sensitive Word in Path"),
    ("microsoft.com", False, "Microsoft Bare Domain"),
    ("https://login.microsoftonline.com", False, "Microsoft Login Portal"),
    ("apple.com", False, "Apple Bare Domain"),
    ("netflix.com", False, "Netflix Bare Domain"),
    ("spotify.com", False, "Spotify Bare Domain"),
    ("stackoverflow.com", False, "StackOverflow Bare Domain"),
    ("https://stackoverflow.com/questions/tagged/phishing", False, "StackOverflow with 'phishing' in Path"),
    ("linkedin.com", False, "LinkedIn Bare Domain"),
    ("facebook.com", False, "Facebook Bare Domain"),

    # -------------------------------------------------------------
    # Category 2: College & Academic Portals (CHARUSAT / DEPSTAR) (MUST BE SAFE)
    # -------------------------------------------------------------
    ("charusat.ac.in", False, "CHARUSAT University Portal"),
    ("https://charusat.ac.in", False, "CHARUSAT HTTPS"),
    ("http://charusat.ac.in", False, "CHARUSAT HTTP"),
    ("depstar.charusat.ac.in", False, "DEPSTAR Engineering College"),
    ("https://depstar.charusat.ac.in", False, "DEPSTAR HTTPS"),
    ("portal.charusat.ac.in", False, "CHARUSAT Student Portal"),
    ("https://charusat.ac.in/admission.php", False, "CHARUSAT Admission Page"),
    ("gtu.ac.in", False, "GTU University"),
    ("iitb.ac.in", False, "IIT Bombay"),
    ("nptel.ac.in", False, "NPTEL Online Courses"),

    # -------------------------------------------------------------
    # Category 3: Indian Banking & Government Portals (MUST BE SAFE)
    # -------------------------------------------------------------
    ("sbi.co.in", False, "State Bank of India"),
    ("https://www.onlinesbi.sbi", False, "SBI Online Portal"),
    ("hdfcbank.com", False, "HDFC Bank"),
    ("https://netbanking.hdfcbank.com", False, "HDFC Netbanking"),
    ("icicibank.com", False, "ICICI Bank"),
    ("uidai.gov.in", False, "UIDAI Aadhaar Portal"),
    ("incometax.gov.in", False, "Income Tax Portal"),
    ("irctc.co.in", False, "IRCTC Railway Booking"),

    # -------------------------------------------------------------
    # Category 4: Brand Impersonation & Typosquatting (MUST BE PHISHING)
    # -------------------------------------------------------------
    ("paypal-security-update.com", True, "PayPal Brand Impersonation"),
    ("http://paypal-security-update.com/login", True, "PayPal Spoof HTTP Login"),
    ("sbi-kyc-verification.xyz", True, "SBI KYC Verification Scam"),
    ("netflix-billing-update.club", True, "Netflix Billing Phishing"),
    ("appleid-verify-account.top", True, "Apple ID Verify Scam"),
    ("amazon-gift-card-free.ru", True, "Amazon Free Gift Card Scam"),
    ("google-drive-security-check.tk", True, "Google Drive Verify Scam"),
    ("facebook-login-verify.ml", True, "Facebook Login Phishing"),
    ("microsoft-online-support.cf", True, "Microsoft Support Scam"),
    ("instagram-help-copyright.ga", True, "Instagram Copyright Scam"),

    # -------------------------------------------------------------
    # Category 5: Subdomain Brand Spoofing (MUST BE PHISHING)
    # -------------------------------------------------------------
    ("paypal.com.account-verify.xyz", True, "PayPal Subdomain Spoof"),
    ("login.sbi.co.in.attacker-host.com", True, "SBI Subdomain Spoof"),
    ("netflix.com.profile-update.net", True, "Netflix Subdomain Spoof"),
    ("secure.bankofamerica.com.phishsite.ru", True, "BofA Subdomain Spoof"),

    # -------------------------------------------------------------
    # Category 6: IP Host URLs (MUST BE PHISHING)
    # -------------------------------------------------------------
    ("http://192.168.1.1/login.php", True, "Raw Private IP Login"),
    ("http://185.220.101.5/banking/sbi/index.html", True, "Public IP SBI Phishing"),
    ("http://45.33.32.156/paypal/signin", True, "Public IP PayPal Phishing"),

    # -------------------------------------------------------------
    # Category 7: Abuse TLD & Scam Keywords (MUST BE PHISHING)
    # -------------------------------------------------------------
    ("http://secure-login-account.xyz", True, "Scam Keywords on .xyz"),
    ("http://free-crypto-giveaway.top", True, "Crypto Scam on .top"),
    ("http://verify-identity-alert.vip", True, "Identity Verification Scam"),
    ("http://update-wallet-seedphrase.cc", True, "Seedphrase Theft Scam"),

    # -------------------------------------------------------------
    # Category 8: Obfuscation & At-Symbol Attacks (MUST BE PHISHING)
    # -------------------------------------------------------------
    ("http://google.com@attacker-portal.com/login", True, "At-Symbol Credential Masking"),
    ("http://paypal.com:secret@phishing-target.net/verify", True, "Basic-Auth Masking Attack"),
]

def run_deep_test():
    print("=" * 90)
    print("CYBERSHIELD: DEEP COMPREHENSIVE MODEL & BACKEND TEST BATTERY")
    print("=" * 90)

    total = len(TEST_SUITE)
    raw_ml_correct = 0
    backend_correct = 0

    failures = []

    print(f"\nTesting {total} Diverse Real-World & Attack URLs...\n")

    for url, is_phishing_expected, desc in TEST_SUITE:
        # 1. Raw Feature Extraction & Raw ML Prediction
        feats = extract_features(url)
        df_feat = pd.DataFrame([feats])
        prob = model.predict_proba(df_feat)[0]
        raw_phish_prob = prob[1]
        raw_ml_is_phish = bool(raw_phish_prob >= 0.50)

        # 2. Full Backend Pipeline Prediction
        req = URLRequest(url=url, client_type="test_suite")
        backend_resp = predict_url(req)
        backend_is_phish = backend_resp.is_phishing
        backend_confidence = backend_resp.confidence
        risk_level = backend_resp.risk_level

        # Check accuracy
        raw_ok = (raw_ml_is_phish == is_phishing_expected)
        back_ok = (backend_is_phish == is_phishing_expected)

        if raw_ok:
            raw_ml_correct += 1
        if back_ok:
            backend_correct += 1
        else:
            failures.append({
                "url": url,
                "desc": desc,
                "expected": "PHISHING" if is_phishing_expected else "SAFE",
                "backend_got": "PHISHING" if backend_is_phish else "SAFE",
                "raw_ml_prob": round(raw_phish_prob * 100, 1),
                "risk_level": risk_level,
                "confidence": backend_confidence
            })

    print("-" * 90)
    print(f"RESULTS SUMMARY:")
    print(f"Total Test Cases:            {total}")
    print(f"Raw ML Model Accuracy:       {raw_ml_correct}/{total} ({raw_ml_correct/total*100:.2f}%)")
    print(f"Full Backend System Accuracy:{backend_correct}/{total} ({backend_correct/total*100:.2f}%)")
    print("-" * 90)

    if failures:
        print(f"\n[!] FOUND {len(failures)} FAILURES / MISCLASSIFICATIONS:\n")
        for f in failures:
            print(f"URL: {f['url']}")
            print(f"  Description:  {f['desc']}")
            print(f"  Expected:     {f['expected']}")
            print(f"  Backend Got:  {f['backend_got']} (Confidence: {f['confidence']}%, Risk: {f['risk_level']})")
            print(f"  Raw ML Prob:  {f['raw_ml_prob']}% Phishing")
            print()
    else:
        print("\n[SUCCESS] PERFECT 100% SCORE! All test cases passed with zero errors!")

if __name__ == "__main__":
    run_deep_test()
