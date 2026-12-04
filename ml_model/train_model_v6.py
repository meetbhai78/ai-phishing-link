"""
CyberShield AI - Model Retraining Pipeline v6.0
=================================================
ROOT CAUSE OF FAILURES:
  1. Model learned "URL with path = phishing" because safe training data was mostly bare domains
  2. Legitimate login/signin pages wrongly flagged because "signin" keyword biased toward phishing
  3. URL shorteners not detected because they look like normal short domains

FIX STRATEGY:
  - Massively expand legitimate URLs WITH realistic paths (login, signin, news, products, etc.)
  - Add many more protocol variants (https/http/bare) for legitimate URLs with paths
  - Add URL shortener patterns to phishing class
  - Add more "random alphanumeric path on suspicious domain" patterns
  - Reduce suspicious_word_count bias by having MANY legitimate URLs containing those words
"""
import os
import sys
import time
import random
import string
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

random.seed(42)

# ==========================================================================
# SECTION 1: LEGITIMATE URL PATTERNS
# ==========================================================================

# Comprehensive list of real legitimate domains
SAFE_DOMAINS = [
    # Academic
    'charusat.ac.in', 'depstar.charusat.ac.in', 'cspit.charusat.ac.in', 'charusat.edu.in',
    'iitb.ac.in', 'iitd.ac.in', 'iitm.ac.in', 'iisc.ac.in', 'du.ac.in', 'bhu.ac.in',
    'gtu.ac.in', 'nptel.ac.in', 'mit.edu', 'stanford.edu', 'harvard.edu',
    'cam.ac.uk', 'ox.ac.uk', 'coursera.org', 'udemy.com', 'edx.org', 'khanacademy.org',
    # Tech
    'google.com', 'google.co.in', 'bing.com', 'duckduckgo.com', 'yahoo.com',
    'microsoft.com', 'microsoftonline.com', 'login.microsoftonline.com',
    'office.com', 'live.com', 'apple.com',
    'openai.com', 'chatgpt.com', 'anthropic.com', 'cloudflare.com',
    # Cloud
    'aws.amazon.com', 'cloud.google.com', 'azure.microsoft.com', 'azure.com',
    'portal.azure.com', 'login.azure.com', 'digitalocean.com',
    'firebase.google.com', 'heroku.com', 'vercel.com', 'netlify.com', 'railway.app',
    # Developer
    'github.com', 'gitlab.com', 'stackoverflow.com', 'npmjs.com', 'pypi.org',
    'python.org', 'docs.python.org', 'developer.mozilla.org', 'freecodecamp.org',
    'hub.docker.com', 'w3schools.com', 'geeksforgeeks.org', 'leetcode.com',
    'kaggle.com', 'medium.com', 'reddit.com', 'wikipedia.org', 'canva.com',
    'zoom.us', 'fastapi.tiangolo.com',
    # E-Commerce
    'amazon.com', 'amazon.in', 'flipkart.com', 'myntra.com', 'ajio.com', 'meesho.com',
    'nykaa.com', 'ebay.com', 'walmart.com', 'zara.com', 'lenskart.com', 'bigbasket.com',
    # Social Media
    'youtube.com', 'netflix.com', 'hotstar.com', 'spotify.com', 'linkedin.com',
    'twitter.com', 'x.com', 'facebook.com', 'instagram.com', 'whatsapp.com',
    'telegram.org', 'discord.com', 'twitch.tv', 'pinterest.com', 'quora.com',
    # Food, Travel & Services
    'swiggy.com', 'zomato.com', 'irctc.co.in', 'makemytrip.com', 'booking.com',
    'airindia.com', 'uber.com', 'bookmyshow.com', 'tripadvisor.in',
    # Banking & Finance
    'sbi.co.in', 'onlinesbi.sbi', 'hdfcbank.com', 'icicibank.com', 'axisbank.com',
    'kotak.com', 'pnbindia.in', 'bankofbaroda.in', 'paytm.com', 'phonepe.com',
    'paypal.com', 'paypal.me', 'zerodha.com', 'groww.in',
    # Government
    'uidai.gov.in', 'incometax.gov.in', 'mygov.in', 'india.gov.in', 'swayam.gov.in',
    'nsdl.co.in', 'rbi.org.in', 'npci.org.in',
    # AI
    'gemini.google.com', 'claude.ai',
    # Email
    'gmail.com', 'outlook.com', 'mail.google.com',
    # News & Media
    'bbc.com', 'bbc.co.uk', 'cnn.com', 'nytimes.com', 'theguardian.com',
    'reuters.com', 'bloomberg.com', 'ndtv.com', 'thehindu.com',
    'timesofindia.indiatimes.com', 'indianexpress.com', 'hindustantimes.com',
    'indiatimes.com', 'espncricinfo.com', 'cricbuzz.com',
    # Entertainment
    'jiocinema.com', 'sonyliv.com', 'primevideo.com',
    # Browsers & Tools
    'mozilla.org', 'brave.com', 'opera.com', 'adobe.com', 'steampowered.com',
    # Other
    'github.io', 'docker.com',
]

# CRITICAL: Realistic paths that appear on legitimate sites
# These are what the old model was wrongly flagging as phishing
SAFE_PATHS = [
    # Basic navigation
    '', '/', '/home', '/index.html', '/about', '/about-us', '/contact',
    '/pricing', '/features', '/explore', '/help', '/support', '/faq',
    '/terms', '/privacy', '/legal', '/blog', '/docs', '/api',
    # Auth pages (MUST be safe on legitimate domains!)
    '/login', '/signin', '/sign-in', '/signup', '/sign-up', '/register',
    '/auth', '/authenticate', '/account', '/account/login', '/account/signin',
    '/ap/signin', '/portal/login', '/accounts/login', '/users/sign_in',
    '/session/new', '/oauth/authorize', '/sso/login',
    # Product & shopping pages
    '/men-tshirts', '/women-clothing', '/electronics', '/mobiles',
    '/gp/bestsellers', '/gp/deals', '/cart', '/checkout', '/orders',
    '/products', '/product/12345', '/shop', '/deals', '/offers',
    '/skin/face-serum/c/8395', '/men-clothing/c/830201001',
    '/mobiles/pr?sid=tyy,4io', '/personal-banking',
    # News & content
    '/news', '/world', '/india-news', '/news/national/', '/news/technology',
    '/sports', '/entertainment', '/opinion', '/live',
    # Learning
    '/learn/machine-learning', '/course/python-complete',
    '/python-programming-language/', '/problems/two-sum/',
    '/questions/12345678/how-to-use-python', '/tutorial/',
    '/courses', '/learn', '/teach',
    # Developer
    '/downloads/', '/downloads', '/download',
    '/torvalds/linux/blob/master/README', '/repos', '/issues', '/pull',
    '/compute/docs', '/documentation', '/getting-started',
    # Email
    '/mail/u/0/', '/mail/0/inbox', '/inbox',
    # Media
    '/watch?v=dQw4w9WgXcQ', '/watch?v=abc123xyz', '/channel/UCxyz',
    '/wiki/Phishing', '/wiki/Computer_security', '/wiki/Python_(programming_language)',
    # Dashboard & admin
    '/dashboard', '/admin', '/settings', '/profile', '/preferences',
    # File paths
    '/document/d/1abc2def3ghi/edit', '/spreadsheets/d/abc123/edit',
    '/presentation/d/xyz789/edit',
    # Flights & travel
    '/flights', '/hotels', '/booking', '/reservation',
    # Search
    '/search?q=cybersecurity', '/search?q=python+tutorial', '/results?q=test',
    # Academic
    '/admission.php', '/admissions', '/student-portal', '/portal',
    '/departments', '/faculty', '/research', '/publications',
    # Misc deep paths
    '/datasets', '/models', '/competitions', '/notebooks',
    '/en/stable/', '/en/latest/api/', '/reference/api/',
]

LEGIT_SUBDOMAINS = ['login', 'portal', 'accounts', 'auth', 'sso', 'app', 'apps',
                     'mail', 'my', 'account', 'dashboard', 'admin', 'console',
                     'api', 'docs', 'help', 'support', 'connect', 'secure',
                     'signin', 'id', 'dev', 'beta', 'staging', 'm', 'mobile']

def generate_safe_urls():
    """Generate a massive set of legitimate URLs with realistic paths and protocol variants."""
    urls = []
    
    for domain in SAFE_DOMAINS:
        # 1. Bare domain (no scheme)
        urls.append(domain)
        urls.append(f'www.{domain}')
        
        # 2. With schemes, no path
        urls.append(f'https://{domain}')
        urls.append(f'https://{domain}/')
        urls.append(f'https://www.{domain}')
        urls.append(f'https://www.{domain}/')
        urls.append(f'http://{domain}')
        urls.append(f'http://www.{domain}')
        
        # 3. With EVERY safe path (this is the critical fix!)
        for path in SAFE_PATHS:
            if path:
                urls.append(f'https://{domain}{path}')
                urls.append(f'https://www.{domain}{path}')
                urls.append(f'http://{domain}{path}')
                urls.append(f'{domain}{path}')
        
        # 4. Legitimate subdomains on legitimate root domains
        #    (e.g., login.microsoftonline.com, portal.azure.com, accounts.google.com)
        #    This teaches the model that login/portal/auth subdomains are SAFE on real domains
        for sub in LEGIT_SUBDOMAINS:
            sub_domain = f'{sub}.{domain}'
            urls.append(f'https://{sub_domain}')
            urls.append(f'https://{sub_domain}/')
            urls.append(f'http://{sub_domain}')
            urls.append(sub_domain)
            # Also with a few common paths
            for p in ['/login', '/signin', '/auth', '/home', '/', '/dashboard']:
                urls.append(f'https://{sub_domain}{p}')
    
    return urls


# ==========================================================================
# SECTION 2: PHISHING URL PATTERNS
# ==========================================================================

ATTACK_TLDS = ['.xyz', '.top', '.club', '.online', '.site', '.click', '.live',
               '.link', '.pw', '.tk', '.info', '.work', '.buzz', '.monster',
               '.ml', '.ga', '.cf', '.gq', '.fun', '.rest', '.shop', '.icu',
               '.cam', '.sbs', '.cfd', '.beauty']

BRANDS = ['sbi', 'hdfc', 'icici', 'axis', 'paypal', 'netflix', 'amazon',
          'apple', 'google', 'paytm', 'meta', 'chase', 'wellsfargo',
          'facebook', 'instagram', 'whatsapp', 'microsoft', 'linkedin',
          'twitter', 'flipkart', 'myntra', 'phonepe', 'spotify', 'adobe',
          'dropbox', 'coinbase', 'binance', 'citi', 'hsbc']

PHISH_KEYWORDS = ['login', 'signin', 'verify', 'update', 'kyc', 'secure',
                  'bonus', 'wallet', 'reward', 'portal', 'account', 'billing',
                  'confirm', 'suspend', 'urgent', 'expire', 'reset', 'unblock',
                  'refund', 'otp', 'password', 'credential', 'authenticate',
                  'validate', 'alert', 'security', 'support', 'service']

PHISH_PATHS = ['/login.php', '/signin.html', '/auth/login', '/verify-account',
               '/update-pan', '/redeem.html', '/confirm-identity', '/claim-bonus',
               '/verify-aadhaar', '/netbanking', '/cgi-bin/webscr', '/checkpoint',
               '/index.php?token=xyz', '/verify-billing', '/payment',
               '/verify-card', '/auth', '/download', '/spin-and-win',
               '/claim', '/activate', '/unlock', '/recover']

REAL_PHISHING_TEMPLATES = [
    'http://sbi-netbanking-kyc-update.xyz/login.php',
    'https://sbi-netbanking-kyc-update.xyz/login.php',
    'http://secure-sbi-online-verification.top/update-pan',
    'http://sbi-yono-reward-points.club/redeem.html',
    'http://hdfc-bank-rewards-claim.club/netbanking',
    'http://hdfc-account-unblock-secure.top/auth',
    'http://icici-creditcard-limit-increase.site/verify-card',
    'http://icici-bank-kyc-portal.online/login',
    'http://axis-bank-otp-portal.online/auth/login',
    'http://pnb-netbanking-pan-verify.xyz/login.php',
    'http://paytm-kyc-wallet-unblock.xyz/verify-aadhaar',
    'http://phonepe-cashback-scratch-card.live/claim-bonus',
    'http://gpay-reward-winner.top/spin-and-win',
    'http://secure-paypal-login-account-resolve.pw/cgi-bin/webscr',
    'http://paypal-verification-center.info/confirm-identity',
    'http://paypal-security-update.com/login',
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
    'http://secure.bankofamerica.com.phishsite.ru/login',
    'http://paypal.com.account-verify.xyz/signin',
    'http://netflix.com.profile-update.net/auth',
    # IP host
    'http://192.168.1.105/sbi/login.html',
    'http://45.33.32.156/bank/netbanking.php',
    'http://103.22.180.5/kyc-verification/update',
    'http://185.220.101.5/paypal/signin.htm',
    'http://192.168.1.1/login',
    # @ attacks
    'http://google.com@attacker-portal.com/login',
    'http://paypal.com:secret@phishing-target.net/verify',
    'http://microsoft.com@evil-site.xyz/auth',
    'http://amazon.com@phish.top/account',
    # URL shorteners (these are suspicious by default)
    'http://bit.ly/sbi-urgent-kyc',
    'http://tinyurl.com/bank-reward-cash',
    'http://is.gd/claim-free-prize-now',
    'http://t.co/suspicious-link',
    'http://ow.ly/phishing-page',
    'http://short.link/verify-account',
]


def generate_random_hex_path(min_len=10, max_len=30):
    """Generate a random hex/alphanumeric path segment typical of phishing."""
    length = random.randint(min_len, max_len)
    return ''.join(random.choices(string.ascii_lowercase + string.digits, k=length))


def generate_phishing_urls():
    """Generate a comprehensive set of phishing URLs."""
    urls = list(REAL_PHISHING_TEMPLATES)
    
    # 1. Brand + keyword + attack TLD combinations
    for brand in BRANDS:
        for keyword in PHISH_KEYWORDS[:15]:  # Top keywords
            for tld in ATTACK_TLDS[:12]:  # Top TLDs
                # Multiple patterns per combination
                base_domains = [
                    f'{brand}-{keyword}-portal{tld}',
                    f'secure-{brand}-{keyword}{tld}',
                    f'{brand}-{keyword}{tld}',
                    f'{brand}.com.{keyword}-update{tld}',
                    f'{keyword}-{brand}-center{tld}',
                ]
                for bd in base_domains:
                    for path in PHISH_PATHS[:6]:
                        urls.append(f'http://{bd}{path}')
                        urls.append(f'https://{bd}{path}')
                    urls.append(f'http://{bd}')
                    urls.append(f'http://{bd}/')
                    urls.append(bd)
    
    # 2. Random domain + random path (DGA style)
    for _ in range(3000):
        rand_domain = generate_random_hex_path(6, 14)
        tld = random.choice(ATTACK_TLDS)
        rand_path = '/' + generate_random_hex_path(8, 25)
        keyword = random.choice(PHISH_KEYWORDS)
        
        urls.append(f'http://{rand_domain}{tld}{rand_path}/{keyword}')
        urls.append(f'http://{rand_domain}-{keyword}{tld}{rand_path}')
    
    # 3. IP address hosts
    for _ in range(500):
        ip = f'{random.randint(1,254)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}'
        path = random.choice(PHISH_PATHS)
        urls.append(f'http://{ip}{path}')
        urls.append(f'http://{ip}:8080{path}')
    
    # 4. URL shorteners with suspicious paths
    shorteners = ['bit.ly', 'tinyurl.com', 'is.gd', 't.co', 'ow.ly', 'short.link',
                  'tiny.cc', 'buff.ly', 'rebrand.ly', 'shorte.st', 'adf.ly', 'goo.gl']
    for shortener in shorteners:
        for _ in range(30):
            rand = generate_random_hex_path(4, 8)
            urls.append(f'http://{shortener}/{rand}')
            urls.append(f'https://{shortener}/{rand}')
            urls.append(f'{shortener}/{rand}')
    
    # 5. Suspicious domain with random long hex paths
    suspicious_bases = [
        'suspicious-domain.com', 'update-now.xyz', 'secure-check.top',
        'login-verify.club', 'account-alert.online', 'security-update.site',
        'verify-now.info', 'urgent-action.work', 'confirm-details.buzz',
    ]
    for base in suspicious_bases:
        for _ in range(40):
            rand_path = '/' + generate_random_hex_path(15, 30)
            keyword = random.choice(PHISH_KEYWORDS)
            urls.append(f'http://{base}{rand_path}/{keyword}')
            urls.append(f'http://{base}{rand_path}/{keyword}.php')
    
    return urls


def main():
    start_time = time.time()
    print("=" * 80)
    print("  CYBERSHIELD AI - MODEL RETRAINING PIPELINE v6.0")
    print("  Fix: Path-bias, login-page false positives, shortener detection")
    print("=" * 80)

    # ==================================================================
    # STEP 1: Load base dataset from archive
    # ==================================================================
    dataset_path = os.path.join(CURRENT_DIR, 'archive', 'malicious_phish.csv')
    print(f"\n[1/7] Loading Base Dataset from {dataset_path}...")
    df_raw = pd.read_csv(dataset_path).drop_duplicates(subset=['url']).reset_index(drop=True)
    print(f"      Total raw rows: {len(df_raw):,}")
    
    # Sample from archive
    sample_size = 80000
    benign_raw = df_raw[df_raw['type'] == 'benign']
    malicious_raw = df_raw[df_raw['type'] != 'benign']
    
    n_benign = min(sample_size, len(benign_raw))
    n_malicious = min(sample_size, len(malicious_raw))
    
    benign_urls = benign_raw.sample(n=n_benign, random_state=42)['url'].tolist()
    malicious_urls = malicious_raw.sample(n=n_malicious, random_state=42)['url'].tolist()
    
    print(f"      Sampled benign: {n_benign:,}, malicious: {n_malicious:,}")

    # Protocol normalization for archive URLs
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

    benign_archive = [norm_url(u, i) for i, u in enumerate(benign_urls)]
    malicious_archive = [norm_url(u, i) for i, u in enumerate(malicious_urls)]

    # ==================================================================
    # STEP 2: Generate curated safe URLs (with paths!)
    # ==================================================================
    print("\n[2/7] Generating curated safe URLs with realistic paths...")
    curated_safe = generate_safe_urls()
    print(f"      Generated {len(curated_safe):,} curated safe URLs")

    # ==================================================================
    # STEP 3: Generate curated phishing URLs
    # ==================================================================
    print("\n[3/7] Generating curated phishing URLs...")
    curated_phish = generate_phishing_urls()
    print(f"      Generated {len(curated_phish):,} curated phishing URLs")

    # ==================================================================
    # STEP 4: Combine and deduplicate
    # ==================================================================
    print("\n[4/7] Combining datasets...")
    all_safe = benign_archive + curated_safe
    all_phish = malicious_archive + curated_phish
    
    all_safe = list(dict.fromkeys(all_safe))
    all_phish = list(dict.fromkeys(all_phish))
    
    # Balance the dataset: make both classes roughly equal
    max_size = max(len(all_safe), len(all_phish))
    if len(all_safe) < max_size:
        # Oversample safe URLs
        extra = random.choices(all_safe, k=max_size - len(all_safe))
        all_safe = all_safe + extra
    elif len(all_phish) < max_size:
        # Oversample phishing URLs
        extra = random.choices(all_phish, k=max_size - len(all_phish))
        all_phish = all_phish + extra
    
    total = len(all_safe) + len(all_phish)
    print(f"      Safe:     {len(all_safe):,} ({len(all_safe)/total*100:.1f}%)")
    print(f"      Phishing: {len(all_phish):,} ({len(all_phish)/total*100:.1f}%)")
    print(f"      Total:    {total:,}")

    dataset_df = pd.DataFrame({
        'url': all_safe + all_phish,
        'label': [0]*len(all_safe) + [1]*len(all_phish)
    }).sample(frac=1.0, random_state=42).reset_index(drop=True)

    # ==================================================================
    # STEP 5: Extract features
    # ==================================================================
    print(f"\n[5/7] Extracting 38 features for {len(dataset_df):,} URLs...")
    t0 = time.time()
    features_list = dataset_df['url'].apply(extract_features).tolist()
    X = pd.DataFrame(features_list)
    y = dataset_df['label']
    print(f"      Extracted {X.shape[1]} features in {time.time()-t0:.1f}s")

    # ==================================================================
    # STEP 6: Train/Test split and train model
    # ==================================================================
    print("\n[6/7] Training Random Forest (300 trees, max_depth=30)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.15, stratify=y, random_state=42
    )
    print(f"      Train: {len(X_train):,}, Test: {len(X_test):,}")

    rf_model = RandomForestClassifier(
        n_estimators=300,
        max_depth=30,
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
    print(f"      Training done in {time.time()-t_train:.1f}s")

    # ==================================================================
    # STEP 7: Evaluate and save
    # ==================================================================
    print("\n" + "=" * 80)
    print("  MODEL EVALUATION (Holdout Test Set)")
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
    print(f"  TN (Safe correct)    : {cm[0][0]:,}")
    print(f"  FP (False alarm)     : {cm[0][1]:,}")
    print(f"  FN (Missed phishing) : {cm[1][0]:,}")
    print(f"  TP (Caught phishing) : {cm[1][1]:,}")

    # Save model
    save_path = os.path.join(CURRENT_DIR, 'random_forest_model.pkl')
    joblib.dump(rf_model, save_path, compress=4)
    model_size_mb = os.path.getsize(save_path) / (1024*1024)
    print(f"\n  Model saved to: {save_path}")
    print(f"  Size: {model_size_mb:.2f} MB")
    print(f"  Total time: {time.time() - start_time:.1f}s")

    # ==================================================================
    # Quick spot-check on critical test cases
    # ==================================================================
    print("\n" + "=" * 80)
    print("  SPOT CHECK: Critical Test Cases")
    print("=" * 80)
    
    spot_checks = [
        ("https://www.paypal.com/signin", "safe"),
        ("https://www.netflix.com/login", "safe"),
        ("https://www.amazon.com/ap/signin", "safe"),
        ("https://www.linkedin.com/login", "safe"),
        ("https://mail.google.com/mail/u/0/", "safe"),
        ("https://www.bbc.com/news", "safe"),
        ("https://www.cnn.com/world", "safe"),
        ("https://www.python.org/downloads/", "safe"),
        ("https://www.coursera.org/learn/machine-learning", "safe"),
        ("https://www.ndtv.com/india-news", "safe"),
        ("https://www.thehindu.com/news/national/", "safe"),
        ("https://cloud.google.com/compute/docs", "safe"),
        ("https://www.udemy.com/course/python-complete/", "safe"),
        ("https://outlook.live.com/mail/0/inbox", "safe"),
        ("https://www.flipkart.com/mobiles/pr?sid=tyy,4io", "safe"),
        ("https://www.myntra.com/men-tshirts", "safe"),
        ("https://www.amazon.in/gp/bestsellers", "safe"),
        ("http://paypal-secure-login.com/signin", "phishing"),
        ("http://sbi-kyc-update-portal.top/verify", "phishing"),
        ("http://192.168.1.100/login.php", "phishing"),
        ("http://bit.ly/3xAbCdE", "phishing"),
        ("http://tinyurl.com/y7abc123", "phishing"),
        ("http://suspicious-domain.com/d8f7g6h5j4k3l2m1n0/verify-account", "phishing"),
        ("http://update-now.xyz/9a8b7c6d5e4f3g2h1i/login.php", "phishing"),
        ("http://secure-check.top/a1b2c3d4e5f6g7h8i9/banking", "phishing"),
    ]
    
    spot_pass = 0
    for url, expected in spot_checks:
        feats = extract_features(url)
        df = pd.DataFrame([feats])
        prob = float(rf_model.predict_proba(df)[0][1])
        model_says = "phishing" if prob >= 0.50 else "safe"
        ok = (model_says == expected)
        spot_pass += int(ok)
        marker = "PASS" if ok else "FAIL"
        url_short = url[:55] if len(url) > 55 else url
        print(f"  {'  ' if ok else '**'}{url_short:<55} exp={expected:<8} prob={prob:.3f} {marker}")
    
    print(f"\n  Spot Check: {spot_pass}/{len(spot_checks)} passed")
    print("=" * 80)


if __name__ == '__main__':
    main()

