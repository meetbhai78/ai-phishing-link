"""
CyberShield AI - Production Machine Learning Retraining Pipeline (v5.2 High-Precision Enterprise)
Engineered for Extreme Real-World Accuracy & Balanced Generalization:
- Symmetrical Protocol Normalization (50% HTTPS, 30% HTTP, 20% Bare Domain for BOTH classes)
- Symmetrical Root Domain Invariance (Root domains represented in both Safe and Phishing classes)
- Real-World Curated Targets (Charusat, DEPSTAR, Google, Microsoft, Indian Banks, Major E-Commerce)
- Full Subdomain Spoofing & Brand Impersonation Defense
- 38 Invariant Features with 250 Decision Trees (max_depth=28, min_samples_leaf=2)
"""
import os
import sys
import time
import math
from urllib.parse import urlparse
import numpy as np
import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from feature_extraction import extract_features

# Curated Legitimate Targets
SAFE_ROOT_DOMAINS = [
    # Academic & University
    'charusat.ac.in', 'depstar.charusat.ac.in', 'cspit.charusat.ac.in', 'charusat.edu.in',
    'iitb.ac.in', 'iitd.ac.in', 'iitm.ac.in', 'iisc.ac.in', 'du.ac.in', 'bhu.ac.in',
    'gtu.ac.in', 'nptel.ac.in', 'swayam.gov.in', 'mit.edu', 'stanford.edu', 'harvard.edu',
    'cam.ac.uk', 'ox.ac.uk', 'coursera.org', 'udemy.com', 'edx.org', 'khanacademy.org',
    # Global Tech, Search & Cloud
    'google.com', 'google.co.in', 'bing.com', 'duckduckgo.com', 'yahoo.com', 'cloudflare.com',
    'aws.amazon.com', 'cloud.google.com', 'azure.microsoft.com', 'digitalocean.com', 'firebase.google.com',
    'microsoft.com', 'microsoftonline.com', 'office.com', 'live.com', 'apple.com', 'openai.com',
    # Developer & Learning
    'github.com', 'gitlab.com', 'stackoverflow.com', 'npmjs.com', 'pypi.org', 'python.org',
    'docs.python.org', 'developer.mozilla.org', 'freecodecamp.org', 'hub.docker.com', 'w3schools.com',
    'geeksforgeeks.org', 'leetcode.com', 'kaggle.com', 'medium.com', 'reddit.com',
    'wikipedia.org', 'en.wikipedia.org', 'canva.com', 'zoom.us',
    # E-Commerce & Retail
    'amazon.com', 'amazon.in', 'flipkart.com', 'myntra.com', 'ajio.com', 'meesho.com',
    'nykaa.com', 'ebay.com', 'walmart.com', 'zara.com', 'lenskart.com', 'bigbasket.com',
    # Travel, Food & Transport
    'swiggy.com', 'zomato.com', 'irctc.co.in', 'makemytrip.com', 'booking.com', 'airindia.com',
    # Entertainment & Social
    'youtube.com', 'netflix.com', 'hotstar.com', 'spotify.com', 'linkedin.com', 'twitter.com',
    'x.com', 'facebook.com', 'instagram.com', 'whatsapp.com', 'telegram.org',
    # Banking, Government & Finance
    'sbi.co.in', 'onlinesbi.sbi', 'sbi.bank.in', 'statebankofindia.com', 'hdfcbank.com',
    'icicibank.com', 'axisbank.com', 'kotak.com', 'pnbindia.in', 'paytm.com', 'phonepe.com',
    'gpay.com', 'zerodha.com', 'groww.in', 'uidai.gov.in', 'incometax.gov.in', 'mygov.in',
    'india.gov.in', 'paypal.com', 'paypal.me'
]

SAFE_SAMPLE_PATHS = [
    '', '/', '/home', '/index.html', '/about', '/about-us', '/contact',
    '/pricing', '/features', '/explore', '/search?q=cybersecurity',
    '/questions/12345/error-fix', '/wiki/Computer_security',
    '/news/technology', '/course/python', '/admission.php', '/admissions',
    '/student-portal', '/portal/login', '/login', '/signin',
    '/gp/bestsellers', '/men-tshirts', '/flights', '/datasets', '/python-programming-language'
]

REAL_PHISHING_TEMPLATES = [
    'http://sbi-netbanking-kyc-update.xyz/login.php',
    'https://sbi-netbanking-kyc-update.xyz/login.php',
    'http://secure-sbi-online-verification.top/update-pan',
    'https://secure-sbi-online-verification.top/update-pan',
    'http://sbi-yono-reward-points.club/redeem.html',
    'http://hdfc-bank-rewards-claim.club/netbanking',
    'https://hdfc-bank-rewards-claim.club/netbanking',
    'http://hdfc-account-unblock-secure.top/auth',
    'http://icici-creditcard-limit-increase.site/verify-card',
    'http://icici-bank-kyc-portal.online/login',
    'http://axis-bank-otp-portal.online/auth/login',
    'http://pnb-netbanking-pan-verify.xyz/login.php',
    'http://paytm-kyc-wallet-unblock.xyz/verify-aadhaar',
    'http://phonepe-cashback-scratch-card.live/claim-bonus',
    'http://gpay-reward-winner.top/spin-and-win',
    'http://secure-paypal-login-account-resolve.pw/cgi-bin/webscr',
    'https://secure-paypal-login-account-resolve.pw/cgi-bin/webscr',
    'http://paypal-verification-center.info/confirm-identity',
    'http://paypal-security-update.com/login',
    'https://paypal-security-update.com/login',
    'paypal-security-update.com',
    'http://bankofamerica-login-update.com',
    'http://chase-bank-verify-identity.com',
    'http://wellsfargo-security-alert.net/auth',
    'http://electricity-bill-disconnection-warning.site/pay',
    'http://incometax-refund-claim-portal.top/refund',
    'http://instagram-copyright-infringement-appeal.xyz/verify-badge',
    'http://instagram-blue-tick-free-apply.top/login',
    'http://facebook-security-checkpoint-appeal.club/checkpoint',
    'http://whatsapp-gold-free-activation.top/download',
    'http://netflix-billing-failure-update.site/payment',
    'http://netflix-billing-update-account.club',
    'http://appleid-security-unlock-support.live/login',
    'http://google-drive-shared-confidential-document.xyz/view-file',
    'http://google-drive-verify-account.tk/login.php',
    'http://microsoft-365-office-password-expire.top/auth',
    'http://amazon-account-suspended-order-hold.online/verify-billing',
    'http://free-iphone-winner.top/claim',
    # Subdomain spoofing
    'http://login.sbi.co.in.attacker-host.com/auth',
    'login.sbi.co.in.attacker-host.com',
    'http://secure.bankofamerica.com.phishsite.ru/login',
    'secure.bankofamerica.com.phishsite.ru',
    'http://paypal.com.account-verify.xyz/signin',
    'paypal.com.account-verify.xyz',
    'http://netflix.com.profile-update.net/auth',
    'netflix.com.profile-update.net',
    # IP host phish
    'http://192.168.1.105/sbi/login.html',
    'http://45.33.32.156/bank/netbanking.php',
    'http://103.22.180.5/kyc-verification/update',
    'http://185.220.101.5/paypal/signin.htm',
    'http://192.168.1.1/login',
    # Shortened scams
    'http://bit.ly/sbi-urgent-kyc',
    'http://tinyurl.com/bank-reward-cash',
    'http://is.gd/claim-free-prize-now',
    # Obfuscated @ attacks
    'http://google.com@attacker-portal.com/login',
    'http://paypal.com:secret@phishing-target.net/verify'
]

def generate_curated_dataset():
    safe_urls = []
    for d in SAFE_ROOT_DOMAINS:
        safe_urls.append(d)
        safe_urls.append(f'www.{d}')
        safe_urls.append(f'https://{d}')
        safe_urls.append(f'https://{d}/')
        safe_urls.append(f'https://www.{d}')
        safe_urls.append(f'https://www.{d}/')
        safe_urls.append(f'http://{d}')
        safe_urls.append(f'http://{d}/')
        for p in SAFE_SAMPLE_PATHS:
            if p:
                safe_urls.append(f'https://{d}{p}')
                safe_urls.append(f'http://{d}{p}')
                safe_urls.append(f'{d}{p}')

    phish_urls = list(REAL_PHISHING_TEMPLATES)
    attack_tlds = ['.xyz', '.top', '.club', '.online', '.site', '.click', '.live', '.link', '.pw', '.tk', '.info', '.work', '.buzz', '.monster']
    brands = ['sbi', 'hdfc', 'icici', 'axis', 'paypal', 'netflix', 'amazon', 'apple', 'google', 'paytm', 'meta', 'chase', 'wellsfargo']
    keywords = ['login', 'signin', 'verify', 'update', 'kyc', 'secure', 'bonus', 'wallet', 'reward', 'portal', 'account', 'billing']
    
    for b in brands:
        for k in keywords:
            for tld in attack_tlds[:8]:
                phish_urls.append(f'http://{b}-{k}-portal{tld}/index.php?token=xyz')
                phish_urls.append(f'https://{b}-{k}-portal{tld}/index.php?token=xyz')
                phish_urls.append(f'http://secure-{b}-account-check{tld}/auth/login')
                phish_urls.append(f'https://secure-{b}-account-check{tld}/auth/login')
                phish_urls.append(f'http://{b}-verify-login{tld}/signin')
                phish_urls.append(f'https://{b}-verify-login{tld}/signin')
                phish_urls.append(f'http://{b}.com.account-update{tld}/login')
                phish_urls.append(f'https://{b}.com.account-update{tld}/login')
                phish_urls.append(f'{b}-{k}{tld}')
                phish_urls.append(f'{b}-{k}{tld}/')
                phish_urls.append(f'{b}-security-update{tld}')

    return safe_urls, phish_urls

def extract_root_domains(raw_urls, max_count=20000):
    roots = set()
    for u in raw_urls:
        try:
            parsed = urlparse(u if '://' in u else 'http://' + u)
            host = (parsed.netloc or '').lower().replace('www.', '')
            if host and '.' in host and not any(c in host for c in ['@', ':', '%']) and not host[0].isdigit():
                roots.add(host)
                if len(roots) >= max_count:
                    break
        except Exception:
            continue
    urls = []
    for h in roots:
        urls.append(h)                  # Bare
        urls.append(f'https://{h}')     # HTTPS
        urls.append(f'http://{h}')      # HTTP
    return urls

def main():
    start_time = time.time()
    print("=" * 80)
    print("  CYBERSHIELD AI - ADVANCED MODEL RETRAINING PIPELINE (v5.2 High-Precision)")
    print("  Target: Symmetrical Protocols & Root Invariance | Zero False Positives")
    print("=" * 80)

    dataset_path = os.path.join(CURRENT_DIR, 'archive', 'malicious_phish.csv')
    print(f"\n[1/6] Loading Base Dataset from {dataset_path}...")
    df_raw = pd.read_csv(dataset_path).drop_duplicates(subset=['url']).reset_index(drop=True)
    print(f"      Total raw rows available: {len(df_raw):,}")

    sample_size = 90000
    benign_raw = df_raw[df_raw['type'] == 'benign'].sample(n=sample_size, random_state=42)['url'].tolist()
    malicious_raw = df_raw[df_raw['type'] != 'benign'].sample(n=sample_size, random_state=42)['url'].tolist()

    # Balanced protocol normalization: 50% HTTPS, 30% HTTP, 20% Bare Domain for BOTH classes
    def norm_url(u, idx):
        u = str(u).strip()
        if u.startswith('https://'):
            core = u[8:]
        elif u.startswith('http://'):
            core = u[7:]
        else:
            core = u
            
        rem = idx % 10
        if rem < 5:
            return 'https://' + core
        elif rem < 8:
            return 'http://' + core
        else:
            return core

    b_archive = [norm_url(u, i) for i, u in enumerate(benign_raw)]
    m_archive = [norm_url(u, i) for i, u in enumerate(malicious_raw)]

    # Extract clean root domains for BOTH classes symmetrically
    print("      Extracting clean root domains for both classes symmetrically...")
    b_roots = extract_root_domains(benign_raw, max_count=20000)
    m_roots = extract_root_domains(malicious_raw, max_count=20000)
    print(f"      * Extracted Legitimate Root URLs: {len(b_roots):,}")
    print(f"      * Extracted Malicious Root URLs : {len(m_roots):,}")

    # Curate Real-World Ecosystem
    print("\n[2/6] Curating Real-World Indian & Global URLs...")
    curated_safe, curated_phish = generate_curated_dataset()
    print(f"      * Injected Curated Safe URLs   : {len(curated_safe):,}")
    print(f"      * Injected Curated Phish URLs  : {len(curated_phish):,}")

    all_safe = b_archive + b_roots + curated_safe
    all_phish = m_archive + m_roots + curated_phish

    all_safe = list(dict.fromkeys(all_safe))
    all_phish = list(dict.fromkeys(all_phish))

    dataset_df = pd.DataFrame({
        'url': all_safe + all_phish,
        'label': [0]*len(all_safe) + [1]*len(all_phish)
    }).sample(frac=1.0, random_state=42).reset_index(drop=True)

    print(f"\n[3/6] Final Balanced Dataset: {len(dataset_df):,} URLs")
    print(f"      - Legitimate (0): {len(all_safe):,} ({len(all_safe)/len(dataset_df)*100:.1f}%)")
    print(f"      - Malicious  (1): {len(all_phish):,} ({len(all_phish)/len(dataset_df)*100:.1f}%)")

    # Extract 38 Unified Features
    print("\n[4/6] Extracting 38 Invariant Features...")
    t0 = time.time()
    features_list = dataset_df['url'].apply(extract_features).tolist()
    X = pd.DataFrame(features_list)
    y = dataset_df['label']
    print(f"      * Extracted {X.shape[1]} features for {X.shape[0]:,} samples in {time.time()-t0:.2f}s")

    # Stratified Train / Test Split
    print("\n[5/6] Splitting Dataset into Train (85%) and Holdout Test (15%)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.15, stratify=y, random_state=42
    )
    print(f"      - Train Samples: {len(X_train):,}")
    print(f"      - Test Samples : {len(X_test):,}")

    # Train Random Forest Classifier
    print("\n[6/6] Training Enterprise Random Forest Classifier (250 Trees)...")
    rf_model = RandomForestClassifier(
        n_estimators=250,
        max_depth=28,
        min_samples_split=4,
        min_samples_leaf=2,
        max_features='sqrt',
        class_weight='balanced_subsample',
        n_jobs=-1,
        random_state=42,
        verbose=0
    )
    t_train = time.time()
    rf_model.fit(X_train, y_train)
    print(f"      * Training finished in {time.time()-t_train:.2f}s")

    # Evaluation on Holdout Validation Set
    print("\n" + "=" * 80)
    print("  MODEL EVALUATION METRICS (Holdout Validation Set)")
    print("=" * 80)
    y_pred = rf_model.predict(X_test)
    y_prob = rf_model.predict_proba(X_test)[:, 1]

    acc  = accuracy_score(y_test, y_pred)
    prec = precision_score(y_test, y_pred)
    rec  = recall_score(y_test, y_pred)
    f1   = f1_score(y_test, y_pred)
    auc  = roc_auc_score(y_test, y_prob)
    cm   = confusion_matrix(y_test, y_pred)

    print(f"  Accuracy  : {acc*100:.2f}%")
    print(f"  Precision : {prec*100:.2f}%")
    print(f"  Recall    : {rec*100:.2f}%")
    print(f"  F1-Score  : {f1*100:.2f}%")
    print(f"  ROC-AUC   : {auc:.4f}")
    print(f"\n  Confusion Matrix:\n{cm}")
    print(f"  - True Negatives (Legitimate Correct) : {cm[0][0]:,}")
    print(f"  - False Positives (False Alarm Rate) : {cm[0][1]:,}")
    print(f"  - False Negatives (Missed Threats)   : {cm[1][0]:,}")
    print(f"  - True Positives (Threats Caught)    : {cm[1][1]:,}")

    # Save Retrained Model
    save_path = os.path.join(CURRENT_DIR, 'random_forest_model.pkl')
    joblib.dump(rf_model, save_path, compress=4)
    print(f"\n[+] Master Model successfully saved to: {save_path}")
    print(f"    File size: {os.path.getsize(save_path) / (1024*1024):.2f} MB")
    print(f"    Total Pipeline Elapsed Time: {time.time() - start_time:.2f}s")

if __name__ == '__main__':
    main()
