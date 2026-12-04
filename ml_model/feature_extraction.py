import re
import math
import unicodedata
from urllib.parse import urlparse
from collections import Counter

# Known two-part Country Code Second-Level Domains (ccSLDs)
KNOWN_2ND_LEVEL_TLDS = {
    'co.in', 'net.in', 'org.in', 'gen.in', 'firm.in', 'ind.in',
    'gov.in', 'edu.in', 'ac.in', 'res.in', 'nic.in', 'bank.in',
    'co.uk', 'org.uk', 'me.uk', 'ltd.uk', 'plc.uk', 'net.uk',
    'com.au', 'net.au', 'org.au', 'edu.au', 'gov.au',
    'com.br', 'net.br', 'org.br', 'gov.br',
    'co.jp', 'ne.jp', 'or.jp', 'ac.jp', 'go.jp',
    'com.sg', 'edu.sg', 'gov.sg',
    'com.my', 'edu.my', 'gov.my',
    'com.cn', 'edu.cn', 'gov.cn',
    'com.ru', 'org.ru', 'net.ru',
    'co.za', 'org.za', 'gov.za'
}

# Official Registered Brand Domains (Used to detect spoofing / typosquatting vs legitimate ownership)
OFFICIAL_BRAND_DOMAINS = {
    'google': {'google.com', 'google.co.in', 'google.co.uk', 'google.ca', 'google.de', 'google.org', 'youtube.com', 'gmail.com', 'google.net'},
    'paypal': {'paypal.com', 'paypal.me'},
    'apple': {'apple.com', 'icloud.com'},
    'microsoft': {'microsoft.com', 'microsoftonline.com', 'live.com', 'office.com', 'bing.com', 'outlook.com', 'windows.com', 'azure.com', 'sharepoint.com', 'skype.com', 'teams.microsoft.com', 'github.com'},
    'amazon': {'amazon.com', 'amazon.in', 'amazon.co.uk', 'amazon.de', 'amazon.ca', 'primevideo.com'},
    'netflix': {'netflix.com'},
    'facebook': {'facebook.com', 'fb.com', 'meta.com'},
    'instagram': {'instagram.com'},
    'sbi': {'sbi.co.in', 'onlinesbi.sbi', 'sbi.bank.in', 'statebankofindia.com'},
    'hdfc': {'hdfcbank.com', 'hdfc.com'},
    'icici': {'icicibank.com', 'icici.com'},
    'axis': {'axisbank.com'},
    'paytm': {'paytm.com', 'paytmbank.com'},
    'flipkart': {'flipkart.com'},
    'myntra': {'myntra.com'},
    'nykaa': {'nykaa.com'},
    'ajio': {'ajio.com'},
    'meesho': {'meesho.com'},
    'chase': {'chase.com'},
    'wellsfargo': {'wellsfargo.com'},
    'bankofamerica': {'bankofamerica.com', 'bofa.com'},
    'citi': {'citi.com', 'citigroup.com', 'online.citi.com'},
    'hsbc': {'hsbc.com', 'hsbc.co.in'},
    'kotak': {'kotak.com', 'kotakbank.com'},
    'pnb': {'pnbindia.in', 'pnb.bank.in'},
    'phonepe': {'phonepe.com'},
    'twitter': {'twitter.com', 'x.com'},
    'linkedin': {'linkedin.com'},
    'ebay': {'ebay.com', 'ebay.in'},
    'dropbox': {'dropbox.com'},
    'adobe': {'adobe.com'},
    'spotify': {'spotify.com'},
    'whatsapp': {'whatsapp.com', 'wa.me'},
    'telegram': {'telegram.org', 't.me'},
    'binance': {'binance.com'},
    'coinbase': {'coinbase.com'},
    'yahoo': {'yahoo.com'},
    'steam': {'steampowered.com', 'steamcommunity.com'},
    'charusat': {'charusat.ac.in', 'charusat.edu.in'},
    'irctc': {'irctc.co.in'},
    'uidai': {'uidai.gov.in'},
    'incometax': {'incometax.gov.in', 'incometaxindiaefiling.gov.in'}
}

# Known Phishing / Disposable / High-Abuse TLDs (Source: Spamhaus, APWG, ICANN abuse reports)
SUSPICIOUS_TLDS = (
    '.xyz', '.top', '.club', '.online', '.site', '.info', '.tk', '.ml',
    '.ga', '.cf', '.gq', '.pw', '.work', '.click', '.link', '.download',
    '.loan', '.win', '.biz', '.cc', '.buzz', '.space', '.monster', '.fun',
    '.rest', '.shop', '.beauty', '.hair', '.quest', '.sbs', '.cfd', '.icu',
    '.cam', '.kim', '.bar', '.pro', '.live', '.fit', '.vip', '.wang',
    '.stream', '.gdn', '.racing', '.bid', '.date', '.trade', '.party',
    '.science', '.surf', '.today', '.host', '.uno', '.tokyo', '.casa'
)

# Cyber Threat & Urgency Keywords
SUSPICIOUS_WORDS = [
    'login', 'signin', 'verify', 'account', 'update', 'security', 'secure', 'banking',
    'bank', 'confirm', 'password', 'credential', 'support', 'service', 'alert',
    'free', 'bonus', 'claim', 'winner', 'gift', 'prize', 'kyc', 'otp',
    'wallet', 'suspend', 'credit', 'debit', 'billing', 'urgent', 'limited', 'expire',
    'reset', 'unblock', 'refund', 'authenticate', 'recheck', 'access', 'validate',
    'aadhaar', 'pan-card', 'disconnection', 'deactivation', 'reactivate', 'invoice',
    'overdue', 'action-required'
]

SHORTENERS = (
    'bit.ly', 'tinyurl.com', 'tinyurl', 'goo.gl', 't.co', 'ow.ly', 'short.link',
    'tiny.cc', 'is.gd', 'buff.ly', 'rebrand.ly', 'shorte.st', 'adf.ly',
    'cutt.ly', 'rb.gy', 't.ly', 'v.gd', 'clck.ru', 'bl.ink', 'shorturl.at',
    's.id', 'qr.ae', 'bc.vc'
)

def split_domain_advanced(domain: str):
    """
    Accurately splits a domain into subdomain, registered root domain, and registered name.
    Properly handles two-part ccSLDs like .co.in, .bank.in, .gov.in, .ac.in, .co.uk.
    """
    domain = domain.lower().strip()
    if domain.startswith('www.'):
        domain = domain[4:]
    parts = domain.split('.')
    if len(parts) >= 3 and '.'.join(parts[-2:]) in KNOWN_2ND_LEVEL_TLDS:
        tld = '.'.join(parts[-2:])
        reg_domain = parts[-3] + '.' + tld
        reg_name = parts[-3]
        subdomain = '.'.join(parts[:-3])
    elif len(parts) >= 2:
        tld = parts[-1]
        reg_domain = parts[-2] + '.' + tld
        reg_name = parts[-2]
        subdomain = '.'.join(parts[:-2])
    else:
        reg_domain = domain
        reg_name = domain
        subdomain = ''
        tld = ''
    return subdomain, reg_domain, reg_name, tld

def entropy(text: str) -> float:
    """Calculates Shannon entropy (measure of character randomness)."""
    if not text:
        return 0.0
    freq = Counter(text)
    n = len(text)
    return round(-sum((c/n) * math.log2(c/n) for c in freq.values()), 4)

def extract_features(url: str) -> dict:
    """
    Extracts 38 advanced lexical, statistical, structural, and behavioral features
    from a URL for phishing and cyber threat detection.
    CyberShield AI - Production Feature Pipeline v5.0 (38 Invariant Features)
    """
    features = {}
    # Defensive Pre-processing: Unicode NFKC normalization + Zero-width / Bidi spoof stripping
    raw_input = unicodedata.normalize('NFKC', str(url).strip())
    url_str = re.sub(r'[\u200b-\u200d\u200e\u200f\ufeff\u202a-\u202e]', '', raw_input)

    # Safe URL parsing with scheme detection
    has_scheme = '://' in url_str
    try:
        parsed = urlparse(url_str if has_scheme else 'https://' + url_str)
        raw_host = (parsed.hostname or '').lower()
        if not raw_host:
            raw_host = (parsed.netloc or '').split('@')[-1].split(':')[0].lower()
        domain = raw_host.replace('www.', '')
        path = parsed.path or ''
        query = parsed.query or ''
        scheme = (parsed.scheme or '').lower() if has_scheme else 'https'
        port = parsed.port
    except Exception:
        domain, path, query, scheme, port = url_str.lower(), '', '', 'https', None

    url_lower = url_str.lower()
    subdomain, reg_domain, reg_name, tld = split_domain_advanced(domain)

    # ── 1. Lexical / Length Features ──────────────────────────────────
    # 1. Full URL length
    features['url_length'] = len(url_str)

    # 2. Domain length
    features['domain_length'] = len(domain)

    # 3. Path length
    features['path_length'] = len(path)

    # 4. Query string length
    features['query_length'] = len(query)

    # ── 2. Protocol / Security ────────────────────────────────────────
    # 5. HTTPS present
    features['has_https'] = 1 if scheme == 'https' else 0

    # 6. HTTP present (non-https)
    features['has_http'] = 1 if scheme == 'http' else 0

    # ── 3. Symbol & Count Features ────────────────────────────────────
    # 7. Number of dots
    features['num_dots'] = url_str.count('.')

    # 8. Number of dots in domain
    features['num_dots_domain'] = domain.count('.')

    # 9. Number of hyphens
    features['num_hyphens'] = url_str.count('-')

    # 10. Number of underscores
    features['num_underscores'] = url_str.count('_')

    # 11. Number of slashes
    features['num_slashes'] = url_str.count('/')

    # 12. Number of question marks
    features['num_question_marks'] = url_str.count('?')

    # 13. Number of equal signs
    features['num_equal_signs'] = url_str.count('=')

    # 14. Number of ampersands
    features['num_ampersands'] = url_str.count('&')

    # 15. Number of hash symbols
    features['num_hashes'] = url_str.count('#')

    # 16. Number of percent signs (URL encoding)
    features['num_percent'] = url_str.count('%')

    # 17. Number of digits in URL
    features['num_digits'] = sum(c.isdigit() for c in url_str)

    # 18. Digit-to-letter ratio
    letters = sum(c.isalpha() for c in url_str)
    features['digit_to_letter_ratio'] = round(features['num_digits'] / (letters + 1), 4)

    # ── 4. Subdomain Features ─────────────────────────────────────────
    # 19. Number of subdomains
    features['num_subdomains'] = len(subdomain.split('.')) if subdomain else 0

    # ── 5. Suspicious Patterns & Anomalies ────────────────────────────
    # 20. Has IP address host (Standard IPv4, IPv6, Hex/Octal/Integer IP evasions)
    clean_dom = domain.split(':')[0].strip('[]')
    ip_v4 = re.compile(r'^(([01]?\d\d?|2[0-4]\d|25[0-5])\.){3}([01]?\d\d?|2[0-4]\d|25[0-5])$')
    is_ip = 0
    if ip_v4.match(clean_dom):
        is_ip = 1
    elif clean_dom.isdigit() and len(clean_dom) >= 8:  # Integer/Decimal IP (e.g. 2130706433)
        is_ip = 1
    elif clean_dom.startswith('0x') or clean_dom.startswith('0X'):  # Hex IP host
        is_ip = 1
    elif ':' in clean_dom and any(c.isdigit() or c in 'abcdefABCDEF' for c in clean_dom):  # IPv6
        is_ip = 1
    features['has_ip'] = is_ip

    # 21. Has @ symbol
    features['has_at_symbol'] = 1 if '@' in url_str else 0

    # 22. Has double slash in path (not protocol)
    after_scheme = url_str.split('://', 1)[1] if '://' in url_str else url_str
    features['has_double_slash'] = 1 if '//' in after_scheme else 0

    # 23. Domain has hyphen (typosquatting indicator)
    features['domain_has_hyphen'] = 1 if '-' in domain else 0

    # 24. Suspicious keyword count
    features['suspicious_word_count'] = sum(1 for w in SUSPICIOUS_WORDS if w in url_lower)

    # 25. Has 'http' in path/query (phishing trick: real domain after fake)
    features['http_in_path'] = 1 if 'http' in path.lower() or 'http' in query.lower() else 0

    # 26. Brand impersonation / spoofing indicator
    # Precision Check: Flag 1 if any high-value brand appears in domain or subdomain
    # AND the registered root domain is NOT in the official brand registry.
    brand_spoof = 0
    for brand, legit_domains in OFFICIAL_BRAND_DOMAINS.items():
        if brand in domain:
            if reg_domain not in legit_domains:
                brand_spoof = 1
                break
    features['brand_in_subdomain'] = brand_spoof

    # 27. URL shortener detected (exact domain or subdomain match to avoid 't.co' matching 'support.com')
    features['is_shortened'] = 1 if any(domain == s or domain.endswith('.' + s) for s in SHORTENERS) else 0

    # ── 6. Entropy / Randomness ───────────────────────────────────────
    # 28. URL entropy (overall randomness)
    features['url_entropy'] = entropy(url_str)

    # 29. Domain entropy (random-looking domains are phishing)
    features['domain_entropy'] = entropy(domain)

    # ── 7. TLD Feature ────────────────────────────────────────────────
    # 30. Suspicious high-risk TLD
    features['suspicious_tld'] = 1 if any(domain.endswith(t) for t in SUSPICIOUS_TLDS) else 0

    # ── 8. Advanced Structural & Behavioral Features (31–38) ───────────
    # 31. Subdomain length
    features['subdomain_length'] = len(subdomain)

    # 32. Number of hyphens in domain specifically (e.g. sbi-kyc-portal-update)
    features['num_hyphens_domain'] = domain.count('-')

    # 33. Number of digits in domain specifically (e.g. update247-bank)
    features['num_digits_domain'] = sum(c.isdigit() for c in domain)

    # 34. Domain digit ratio
    features['domain_digit_ratio'] = round(features['num_digits_domain'] / max(1, len(domain)), 4)

    # 35. Non-standard port flag (e.g. :8080, :8443, :8888)
    features['has_port'] = 1 if port and port not in (80, 443) else 0

    # 36. Punycode / IDN homograph attack indicator (xn-- or raw non-ASCII unicode homoglyph)
    features['has_punycode'] = 1 if ('xn--' in domain or any(ord(c) > 127 for c in domain) or any(ord(c) > 127 for c in url_str)) else 0

    # 37. Vowel-to-letter ratio in domain (detects random DGA generated domains)
    dom_letters = [c for c in domain if c.isalpha()]
    vowels = sum(1 for c in dom_letters if c in 'aeiou')
    features['vowel_ratio_domain'] = round(vowels / max(1, len(dom_letters)), 4)

    # 38. Path entropy (separates normal web paths from randomized attack paths)
    features['path_entropy'] = entropy(path)

    return features
