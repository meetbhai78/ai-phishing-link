import sys, os
sys.path.insert(0, r"d:\5TH SEM\extention")
sys.path.insert(0, r"d:\5TH SEM\extention\backend")
sys.path.insert(0, r"d:\5TH SEM\extention\ml_model")

from backend.main import predict_url, URLRequest

TEST_CASES = [
    # Group 1: College & Academic Targets (CHARUSAT, DEPSTAR, GTU)
    ("charusat.ac.in", False, "CHARUSAT University Bare Domain"),
    ("https://charusat.ac.in", False, "CHARUSAT HTTPS"),
    ("http://charusat.ac.in", False, "CHARUSAT HTTP"),
    ("depstar.charusat.ac.in", False, "DEPSTAR Engineering College"),
    ("https://depstar.charusat.ac.in", False, "DEPSTAR HTTPS"),
    ("portal.charusat.ac.in", False, "CHARUSAT Student Portal"),
    ("https://charusat.ac.in/admission.php", False, "CHARUSAT Admission Page with .php"),
    ("gtu.ac.in", False, "Gujarat Technological University"),
    ("iitb.ac.in", False, "IIT Bombay"),

    # Group 2: Legitimate Global Tech, Social & E-Commerce (With Paths & Sensitive Words)
    ("google.com", False, "Google Bare Domain"),
    ("https://www.google.com", False, "Google Search HTTPS"),
    ("http://google.com", False, "Google Search HTTP"),
    ("https://www.google.com/search?q=cybersecurity+phishing", False, "Google Search with Query"),
    ("youtube.com", False, "YouTube Bare Domain"),
    ("https://www.youtube.com/watch?v=dQw4w9WgXcQ", False, "YouTube Video Link"),
    ("github.com", False, "GitHub Bare Domain"),
    ("https://github.com/login", False, "GitHub Login Page"),
    ("https://accounts.google.com/signin", False, "Google Accounts Official Signin"),
    ("https://www.paypal.com/signin", False, "PayPal Official Signin"),
    ("https://login.microsoftonline.com", False, "Microsoft Official Login"),
    ("https://www.amazon.in", False, "Amazon India"),
    ("https://www.amazon.in/gp/bestsellers", False, "Amazon Bestsellers Deep Path"),
    ("https://www.flipkart.com", False, "Flipkart Official Portal"),
    ("https://www.myntra.com/men-tshirts", False, "Myntra Shopping Deep Path"),
    ("https://en.wikipedia.org/wiki/Computer_security", False, "Wikipedia Deep Page"),

    # Group 3: Legitimate Indian Banking & Government
    ("sbi.co.in", False, "State Bank of India Bare"),
    ("https://www.onlinesbi.sbi", False, "Official SBI NetBanking"),
    ("https://netbanking.hdfcbank.com", False, "Official HDFC NetBanking"),
    ("https://www.icicibank.com", False, "Official ICICI Bank"),
    ("https://irctc.co.in", False, "IRCTC Indian Railways"),
    ("https://uidai.gov.in", False, "UIDAI Aadhaar Official"),
    ("https://incometax.gov.in", False, "Income Tax Official"),

    # Group 4: Brand Impersonation & Typosquatting (Attacks)
    ("paypal-security-update.com", True, "PayPal Brand Impersonation"),
    ("http://paypal-security-update.com/login", True, "PayPal Spoof HTTP Login"),
    ("http://sbi-kyc-verification.xyz/update-pan", True, "SBI KYC Verification Scam"),
    ("http://netflix-billing-update.club/auth", True, "Netflix Billing Phishing"),
    ("http://appleid-verify-account.top/login", True, "Apple ID Verify Scam"),
    ("http://amazon-gift-card-free.ru/claim", True, "Amazon Free Gift Scam"),
    ("http://google-drive-security-check.tk/login.php", True, "Google Drive Verify Scam"),
    ("http://facebook-login-verify.ml/checkpoint", True, "Facebook Login Phishing"),
    ("http://microsoft-online-support.cf/auth", True, "Microsoft Support Scam"),
    ("http://instagram-help-copyright.ga/appeal", True, "Instagram Copyright Scam"),

    # Group 5: Subdomain Spoofing & IP Hosts (Attacks)
    ("login.sbi.co.in.attacker-host.com", True, "SBI Subdomain Brand Spoof"),
    ("secure.bankofamerica.com.phishsite.ru", True, "BofA Subdomain Brand Spoof"),
    ("paypal.com.account-verify.xyz", True, "PayPal Subdomain Spoof"),
    ("http://192.168.1.1/login.php", True, "Raw Private IP Host Login"),
    ("http://185.220.101.5/banking/sbi/index.html", True, "Public IP SBI Phishing"),
    ("http://45.33.32.156/paypal/signin", True, "Public IP PayPal Phishing"),

    # Group 6: Abuse TLDs & Obfuscated Attacks
    ("http://secure-login-account.xyz", True, "Scam Keywords on .xyz"),
    ("http://free-crypto-giveaway.top", True, "Crypto Scam on .top"),
    ("http://verify-identity-alert.vip", True, "Identity Verification Scam"),
    ("http://update-wallet-seedphrase.cc", True, "Seedphrase Theft Scam"),
    ("http://google.com@attacker-portal.com/login", True, "At-Symbol Masking Attack"),
    ("http://paypal.com:secret@phishing-target.net/verify", True, "Basic-Auth Masking Attack"),
]

def run():
    print("=" * 105)
    print("CYBERSHIELD AI - LIVE COMPREHENSIVE LINK VERIFICATION BATTERY")
    print("=" * 105)
    print(f"{'URL':<52} | {'EXPECTED':<8} | {'PREDICTED':<9} | {'CONF':<6} | {'RESULT':<6}")
    print("-" * 105)

    passed = 0
    total = len(TEST_CASES)

    for url, is_phish_exp, desc in TEST_CASES:
        req = URLRequest(url=url, client_type="test_script")
        resp = predict_url(req)
        
        got_phish = resp.is_phishing
        conf = f"{resp.confidence:.1f}%"
        exp_str = "PHISHING" if is_phish_exp else "SAFE"
        got_str = "PHISHING" if got_phish else "SAFE"
        
        ok = (got_phish == is_phish_exp)
        if ok:
            passed += 1
            res_str = "[PASS]"
        else:
            res_str = "[FAIL]"

        display_url = url if len(url) <= 50 else url[:47] + "..."
        print(f"{display_url:<52} | {exp_str:<8} | {got_str:<9} | {conf:<6} | {res_str}")

    print("=" * 105)
    print(f"SUMMARY: {passed}/{total} Tests Passed ({passed/total*100:.1f}%)")
    print("=" * 105)

if __name__ == "__main__":
    run()

