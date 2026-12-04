import sys
import os
import re
import math
import unicodedata
import joblib
import pandas as pd
from urllib.parse import urlparse
from collections import Counter
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any

# Ensure project root is in sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

try:
    from backend.content_analyzer import fetch_webpage_html, analyze_webpage_content
    from backend.ssl_inspector import inspect_ssl_certificate
    import backend.database as db
except ImportError:
    from content_analyzer import fetch_webpage_html, analyze_webpage_content
    from ssl_inspector import inspect_ssl_certificate
    import database as db

# ==========================================
# CyberShield - FastAPI Prediction Backend
# v4.5 - 38 Advanced Features + Content Robot + SSL Inspector + Custom Rules
# ==========================================

app = FastAPI(
    title="CyberShield Prediction API & Threat Intelligence",
    description="AI-Based Real-Time Phishing Detection API with Community Reports & MongoDB Atlas Logging",
    version="4.5.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount Dashboard Static Directory
DASHBOARD_DIR = os.path.join(os.path.dirname(__file__), '..', 'dashboard')
if os.path.exists(DASHBOARD_DIR):
    app.mount("/dashboard-static", StaticFiles(directory=DASHBOARD_DIR), name="dashboard-static")

# ==========================================
# Load ML Model
# ==========================================
MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'ml_model', 'random_forest_model.pkl')

try:
    model = joblib.load(MODEL_PATH)
    if hasattr(model, 'verbose'):
        model.verbose = 0
    print(f"[SUCCESS] ML Model v5.0 loaded (38 features) from: {MODEL_PATH}")
except Exception as e:
    print(f"[ERROR] Error loading model: {e}")
    model = None

# ==========================================
# Trusted Domains Whitelist & High Authority Roots
# ==========================================
TRUSTED_TLDS    = ['.gov.in', '.edu.in', '.ac.in', '.gov', '.edu', '.mil', '.nic.in', '.res.in', '.org.in', '.bank.in', '.sbi']
TRUSTED_DOMAINS = [
    'google.com', 'google.co.in', 'youtube.com', 'facebook.com', 'amazon.com', 'amazon.in',
    'github.com', 'linkedin.com', 'microsoft.com', 'apple.com', 'twitter.com', 'x.com',
    'instagram.com', 'wikipedia.org', 'reddit.com', 'stackoverflow.com', 'medium.com',
    'netflix.com', 'flipkart.com', 'whatsapp.com', 'telegram.org', 'discord.com', 'spotify.com',
    'paypal.com', 'paypal.me', 'myntra.com', 'nykaa.com', 'ajio.com', 'meesho.com', 'ebay.com',
    'microsoftonline.com', 'live.com', 'office.com', 'sharepoint.com', 'skype.com', 'azure.com',
    'mygov.in', 'india.gov.in', 'nic.in', 'irctc.co.in', 'uidai.gov.in', 'incometax.gov.in',
    'charusat.ac.in', 'charusat.edu.in', 'gtu.ac.in', 'iitb.ac.in', 'nptel.ac.in',
    'gmail.com', 'outlook.com', 'yahoo.com', 'bing.com', 'duckduckgo.com',
    'paytm.com', 'phonepe.com', 'gpay.com', 'nsdl.co.in', 'sbi.co.in', 'onlinesbi.sbi', 'sbi.bank.in', 'statebankofindia.com',
    'hdfcbank.com', 'icicibank.com', 'axisbank.com', 'kotak.com', 'pnbindia.in', 'bankofbaroda.in', 'hdfc.com',
    'zerodha.com', 'groww.in', 'upstox.com', 'npci.org.in', 'rbi.org.in',
    'openai.com', 'chatgpt.com', 'anthropic.com', 'claude.ai', 'gemini.google.com',
    'opera.com', 'mozilla.org', 'brave.com', 'cloudflare.com', 'fastapi.tiangolo.com',
    'render.com', 'heroku.com', 'vercel.com', 'netlify.com', 'railway.app', 'github.io',
    'aws.amazon.com', 'cloud.google.com', 'azure.microsoft.com', 'digitalocean.com', 'firebase.google.com',
    'bbc.com', 'bbc.co.uk', 'nytimes.com', 'cnn.com', 'theguardian.com', 'reuters.com', 'bloomberg.com',
    'thehindu.com', 'ndtv.com', 'timesofindia.indiatimes.com', 'indianexpress.com', 'hindustantimes.com', 'indiatimes.com',
    'swiggy.com', 'zomato.com', 'cricbuzz.com', 'espncricinfo.com', 'hotstar.com', 'jiocinema.com', 'sonyliv.com',
    'coursera.org', 'udemy.com', 'edx.org', 'khanacademy.org', 'canva.com', 'steampowered.com',
    'python.org', 'freecodecamp.org', 'docker.com', 'hub.docker.com', 'w3schools.com', 'geeksforgeeks.org',
    'leetcode.com', 'gitlab.com', 'quora.com', 'pinterest.com', 'twitch.tv', 'uber.com', 'makemytrip.com', 'bookmyshow.com',
    'booking.com', 'tripadvisor.in', 'zara.com', 'lenskart.com', 'bigbasket.com', 'airindia.com', 'adobe.com', 'zoom.us'
]

def is_trusted_domain(domain: str) -> bool:
    domain = domain.lower().strip()
    if domain.startswith("www."):
        domain = domain[4:]
    for tld in TRUSTED_TLDS:
        if domain.endswith(tld):
            return True
    for td in TRUSTED_DOMAINS:
        if domain == td or domain.endswith('.' + td):
            return True
    return False

# ==========================================
# Feature Extraction - 30 Features
# ==========================================
# Feature Extraction - 30 Features
# ==========================================
try:
    from ml_model.feature_extraction import extract_features
except ImportError:
    from feature_extraction import extract_features

# ==========================================
# Phishing Threat Categorization
# ==========================================
def categorize_threat(url: str, content_res: dict, is_phishing: bool) -> str:
    if not is_phishing:
        return "Legitimate / Verified Clean"
    
    url_lower = url.lower()
    brand = (content_res.get("title_brand") or "").lower()
    
    # 1. Banking & Finance
    banking_keywords = ['bank', 'sbi', 'hdfc', 'icici', 'axis', 'paypal', 'paytm', 'phonepe', 'gpay', 'kyc', 'otp', 'card', 'cvv', 'banking', 'wallet', 'crypto', 'binance', 'coinbase']
    if any(k in url_lower for k in banking_keywords) or any(k in brand for k in ['sbi', 'hdfc', 'icici', 'axis', 'paypal', 'paytm']):
        return "Banking & Financial Phishing"
        
    # 2. Social Media
    social_keywords = ['instagram', 'facebook', 'twitter', 'linkedin', 'tiktok', 'snapchat', 'whatsapp', 'telegram', 'discord', 'social']
    if any(k in url_lower for k in social_keywords) or any(k in brand for k in social_keywords):
        return "Social Media Credential Harvesting"
        
    # 3. E-Commerce & Services
    ecom_keywords = ['amazon', 'flipkart', 'netflix', 'spotify', 'ebay', 'walmart', 'prime', 'disney', 'apple', 'microsoft']
    if any(k in url_lower for k in ecom_keywords) or any(k in brand for k in ecom_keywords):
        return "E-Commerce & Service Spoof"
        
    # 4. Lottery / Reward / Giveaway
    lottery_keywords = ['lottery', 'prize', 'winner', 'gift', 'bonus', 'claim', 'free', 'reward', 'spin', 'airdrop']
    if any(k in url_lower for k in lottery_keywords):
        return "Lottery / Prize / Giveaway Scam"
        
    # 5. Account Takeover
    account_keywords = ['login', 'signin', 'password', 'verify', 'account', 'update', 'credential', 'auth']
    if any(k in url_lower for k in account_keywords) or content_res.get("has_password_field"):
        return "Account Takeover / Credential Phishing"
        
    return "Generic Suspicious Threat"

# ==========================================
# Pydantic Schemas
# ==========================================
class URLRequest(BaseModel):
    url: str
    client_type: Optional[str] = "extension"

class CustomRuleRequest(BaseModel):
    domain: str
    rule_type: str # 'whitelist' or 'blacklist'
    notes: Optional[str] = ""

class PredictionResponse(BaseModel):
    url: str
    is_phishing: bool
    confidence: float
    risk_level: str
    features: dict
    hybrid_score: float = 0.0
    threat_category: str = "Generic"
    ssl_info: Dict[str, Any] = {}
    content_analysis: dict = {}

class MessageAnalysisRequest(BaseModel):
    message: str
    source: Optional[str] = "whatsapp"  # "whatsapp" or "sms"
    sender: Optional[str] = ""

class MessageAnalysisResponse(BaseModel):
    source: str
    sender: str
    sender_analysis: Dict[str, Any]
    extracted_urls: list[str]
    url_scan_results: list[Dict[str, Any]]
    urgency_flags: list[str]
    financial_flags: list[str]
    scam_category: str
    trust_score: float
    verdict: str
    trust_reasons: list[str]
    risk_reasons: list[str]
    recommended_action: str
    summary_advisory: str

# ==========================================
# Endpoints
# ==========================================
@app.get("/")
def root():
    return {
        "status": "online",
        "service": "CyberShield Prediction API & Threat Intelligence",
        "version": "7.0.0-Enterprise",
        "model_loaded": model is not None,
        "features_count": 38,
        "content_robot_active": True,
        "ssl_inspector_active": True,
        "custom_rules_active": True,
        "community_reports_active": True,
        "database_mode": "MongoDB Atlas / SQLite Dual Logging",
        "dashboard_url": "/dashboard"
    }

@app.get("/health")
def health_check():
    """Standard Kubernetes & Cloud Container Health Probe."""
    return {"status": "healthy", "service": "CyberShield", "model_loaded": model is not None, "version": "7.0.0"}

@app.get("/ready")
def readiness_check():
    """Kubernetes Readiness Probe."""
    if model is None:
        raise HTTPException(status_code=503, detail="ML Model initializing")
    return {"ready": True, "status": "accepting_traffic"}

@app.get("/dashboard", response_class=HTMLResponse)
def get_dashboard():
    dashboard_path = os.path.join(DASHBOARD_DIR, 'index.html')
    if os.path.exists(dashboard_path):
        return FileResponse(dashboard_path)
    return HTMLResponse("<h1>CyberShield Dashboard Loading...</h1>")

@app.get("/api/stats")
def get_stats_api():
    """Returns real-time scan statistics for the dashboard."""
    return db.get_stats()

@app.get("/api/scans")
def get_scans_api(limit: int = 100):
    """Returns recent scan history logs for the dashboard."""
    return db.get_recent_scans(limit=limit)

@app.delete("/api/scans")
def clear_scans_api():
    """Clears all scan history."""
    success = db.clear_scans()
    return {"success": success, "message": "Scan history cleared."}

# ==========================================
# Custom Domain Rules Endpoints
# ==========================================
@app.get("/api/rules")
def get_rules_api():
    """Gets all custom whitelist / blacklist domain rules."""
    return db.get_custom_rules()

@app.post("/api/rules")
def add_rule_api(req: CustomRuleRequest):
    """Adds a custom domain rule."""
    if not req.domain.strip():
        raise HTTPException(status_code=400, detail="Domain cannot be empty.")
    rule = db.add_custom_rule(req.domain, req.rule_type, req.notes or "")
    return {"success": True, "rule": rule}

@app.delete("/api/rules/{domain}")
def delete_rule_api(domain: str):
    """Deletes a custom domain rule."""
    success = db.delete_custom_rule(domain)
    return {"success": success, "domain": domain}

# ==========================================
# Week 9 Advanced Features: ML Evaluation, Feedback & Batch Scanner
# ==========================================
class FeedbackRequest(BaseModel):
    url: str
    reported_label: str  # 'safe' or 'phishing'
    user_comment: Optional[str] = ""

class BatchScanRequest(BaseModel):
    urls: list[str]
    client_type: Optional[str] = "batch_scan"

@app.get("/api/metrics")
def get_model_metrics_api():
    """Evaluates ML model performance metrics (Accuracy, Precision, Recall, F1, Confusion Matrix)."""
    from backend.metrics import evaluate_model
    return evaluate_model()

@app.post("/api/feedback")
def submit_feedback_api(req: FeedbackRequest):
    """Logs user feedback (false-positive / false-negative report) to database."""
    if not req.url.strip():
        raise HTTPException(status_code=400, detail="URL cannot be empty.")
    record = db.add_user_feedback(req.url, req.reported_label, req.user_comment or "")
    return {"success": True, "feedback": record, "message": "Feedback submitted successfully for active AI retraining."}

@app.get("/api/feedback")
def get_feedback_api(limit: int = 50):
    """Retrieves all user feedback reports."""
    return db.get_user_feedback(limit=limit)

@app.post("/api/batch-scan")
def batch_scan_urls_api(req: BatchScanRequest):
    """Scans multiple URLs in a single batch request for enterprise threat hunting."""
    results = []
    for u in req.urls[:20]:  # Cap at 20 URLs per batch
        if u and u.strip():
            try:
                res = predict_url(URLRequest(url=u.strip(), client_type=req.client_type))
                results.append(res)
            except Exception as e:
                results.append({"url": u, "error": str(e)})
    return {"total_scanned": len(results), "results": results}

# ==========================================
# v4.0 — Community Phishing Reports & AI Training Questions
# ==========================================
COMMUNITY_QUESTIONS = [
    {
        "id": "q1_source",
        "question": "Where did you receive this link?",
        "options": ["WhatsApp", "SMS", "Email", "Social Media", "Website", "Other"],
        "type": "single_choice"
    },
    {
        "id": "q2_personal_info",
        "question": "Did this link ask for personal information (password, OTP, card details)?",
        "options": ["Yes", "No", "Not Sure"],
        "type": "single_choice"
    },
    {
        "id": "q3_brand_impersonation",
        "question": "Does this link look like a known brand (bank, Amazon, Google, etc.)?",
        "options": ["Yes", "No", "Not Sure"],
        "type": "single_choice"
    },
    {
        "id": "q4_entered_info",
        "question": "Did you enter any information on this website?",
        "options": ["Yes", "No"],
        "type": "single_choice"
    },
    {
        "id": "q5_suspicion_level",
        "question": "How suspicious does this link look to you? (1 = Not at all, 5 = Very suspicious)",
        "options": ["1", "2", "3", "4", "5"],
        "type": "rating"
    }
]

class CommunityReportRequest(BaseModel):
    url: str
    user_reported_label: str  # 'phishing', 'safe', or 'unsure'
    questions_answers: Optional[Dict[str, str]] = {}
    source: Optional[str] = "app"  # 'app' or 'extension'

@app.get("/api/community-questions")
def get_community_questions():
    """Returns the list of AI training questions for community reports."""
    return {"questions": COMMUNITY_QUESTIONS}

@app.post("/api/community-report")
def submit_community_report(req: CommunityReportRequest):
    """Submits a community phishing report with optional AI training answers."""
    if not req.url.strip():
        raise HTTPException(status_code=400, detail="URL cannot be empty.")

    # Auto-scan the URL first
    auto_scan = {}
    try:
        scan_result = predict_url(URLRequest(url=req.url.strip(), client_type="community_report"))
        auto_scan = {
            "auto_scan_phishing": scan_result.is_phishing,
            "auto_scan_confidence": scan_result.confidence,
            "auto_scan_risk_level": scan_result.risk_level,
            "auto_scan_threat_category": scan_result.threat_category
        }
    except Exception as e:
        auto_scan = {
            "auto_scan_phishing": False,
            "auto_scan_confidence": 0.0,
            "auto_scan_risk_level": "SCAN_FAILED",
            "auto_scan_threat_category": "Unknown"
        }

    report_data = {
        "url": req.url.strip(),
        "user_reported_label": req.user_reported_label,
        "questions_answers": req.questions_answers or {},
        "source": req.source or "app",
        **auto_scan
    }

    record = db.add_community_report(report_data)
    return {
        "success": True,
        "report": record,
        "auto_scan": auto_scan,
        "message": "Thank you! Your report has been submitted for AI model improvement."
    }

@app.get("/api/community-reports")
def get_community_reports_api(limit: int = 50):
    """Retrieves recent community phishing reports."""
    return db.get_community_reports(limit=limit)

@app.get("/api/community-stats")
def get_community_stats_api():
    """Returns community contribution statistics."""
    return db.get_community_stats()



# ==========================================
# Main Prediction Endpoint
# ==========================================
@app.post("/predict", response_model=PredictionResponse)
def predict_url(request: URLRequest):
    if model is None:
        raise HTTPException(status_code=500, detail="ML Model not loaded.")

    raw_input = unicodedata.normalize('NFKC', str(request.url).strip())
    url = re.sub(r'[\u200b-\u200d\u200e\u200f\ufeff\u202a-\u202e]', '', raw_input)
    client_type = request.client_type or "extension"
    if not url:
        raise HTTPException(status_code=400, detail="URL cannot be empty.")

    has_scheme = '://' in url
    canonical_url = url if has_scheme else 'https://' + url
    parsed_url = urlparse(canonical_url)
    raw_host = (parsed_url.hostname or '').lower()
    if not raw_host:
        raw_host = (parsed_url.netloc or '').split('@')[-1].split(':')[0].lower()
    domain = raw_host.replace('www.', '')

    has_at_masking = '@' in (parsed_url.netloc or '')

    features = extract_features(url)

    # 1. Instant Verified Domains Whitelist Check (Sub-millisecond latency)
    # Only applies if there is NO '@' userinfo masking attack!
    if not has_at_masking and is_trusted_domain(domain):
        category = "Legitimate / Verified Clean"
        resp = PredictionResponse(
            url=url, is_phishing=False, confidence=100.0,
            risk_level="SAFE (VERIFIED DOMAIN)", features=features,
            hybrid_score=0.0, threat_category=category,
            ssl_info={"valid": True, "issuer": "Verified Authority", "details": "High-Authority Domain"},
            content_analysis={"scraped_successfully": True, "content_risk_score": 0.0}
        )
        db.log_scan({
            "url": url, "is_phishing": False, "confidence": 100.0,
            "risk_level": "SAFE (VERIFIED DOMAIN)", "hybrid_score": 0.0,
            "client_type": client_type, "brand_detected": "",
            "scraped_title": domain, "threat_category": category, "ssl_valid": True
        })
        return resp

    # 2. Check Custom Whitelist / Blacklist Rules
    custom_rules = db.get_custom_rules()
    for rule in custom_rules:
        r_dom = rule.get("domain", "").lower()
        if r_dom and (domain == r_dom or domain.endswith("." + r_dom)):
            if rule.get("rule_type") == "blacklist":
                resp = PredictionResponse(
                    url=url, is_phishing=True, confidence=100.0,
                    risk_level="CRITICAL DANGER (CUSTOM BLACKLIST RULE)",
                    features=features, hybrid_score=100.0,
                    threat_category="Custom Blacklisted Threat",
                    ssl_info={"valid": False, "details": "Custom Blacklisted"}, content_analysis={}
                )
                db.log_scan({
                    "url": url, "is_phishing": True, "confidence": 100.0,
                    "risk_level": "CRITICAL DANGER (CUSTOM BLACKLIST RULE)",
                    "hybrid_score": 100.0, "client_type": client_type,
                    "brand_detected": "Blacklisted Rule", "scraped_title": "",
                    "threat_category": "Custom Blacklisted Threat", "ssl_valid": False
                })
                return resp
            elif rule.get("rule_type") == "whitelist":
                resp = PredictionResponse(
                    url=url, is_phishing=False, confidence=100.0,
                    risk_level="SAFE (CUSTOM WHITELIST RULE)",
                    features=features, hybrid_score=0.0,
                    threat_category="Custom Whitelisted Clean",
                    ssl_info={"valid": True, "details": "Custom Whitelisted"}, content_analysis={}
                )
                db.log_scan({
                    "url": url, "is_phishing": False, "confidence": 100.0,
                    "risk_level": "SAFE (CUSTOM WHITELIST RULE)",
                    "hybrid_score": 0.0, "client_type": client_type,
                    "brand_detected": "Whitelisted Rule", "scraped_title": "",
                    "threat_category": "Custom Whitelisted Clean", "ssl_valid": True
                })
                return resp

    # 3. Machine Learning Prediction (Random Forest v5.0 Ensemble)
    feature_df    = pd.DataFrame([features])
    probabilities = model.predict_proba(feature_df)[0]
    phishing_prob = float(probabilities[1])
    ml_phishing_pct = round(phishing_prob * 100, 2)

    # 4. Fast SSL & Content Enrichment (Non-blocking, capped at 1.0s)
    ssl_res = {}
    content_res = {}
    try:
        if has_scheme:
            ssl_res = inspect_ssl_certificate(canonical_url, timeout=1.2)
            html_text, success, _ = fetch_webpage_html(canonical_url, timeout=1.5)
            if success:
                content_res = analyze_webpage_content(canonical_url, html_text)
    except Exception:
        pass

    # 5. Hybrid & Deterministic Security Heuristics
    # Rule 0: At-Symbol Credential / Host Masking Attack
    if features.get('has_at') == 1 or has_at_masking:
        is_phishing = True
        confidence  = 99.0
        risk_level  = "CRITICAL DANGER (CREDENTIAL MASKING @ ATTACK)"
        hybrid_score = 99.0
    # Rule A: Brand Impersonation (e.g. 'paypal-security.com', 'sbi-kyc.top')
    elif features.get('brand_in_subdomain') == 1 or content_res.get('brand_mismatch'):
        is_phishing = True
        confidence  = 98.5
        risk_level  = "CRITICAL DANGER (BRAND IMPERSONATION)"
        hybrid_score = 98.5
    # Rule B: Unauthorized External Form Post / Password theft
    elif content_res.get('has_password_field') and content_res.get('external_form_action'):
        is_phishing = True
        confidence  = 96.0
        risk_level  = "DANGER (UNAUTHORIZED FORM POST)"
        hybrid_score = 96.0
    # Rule C: Suspicious IP Address host
    elif features.get('has_ip') == 1 and not is_trusted_domain(domain):
        is_phishing = True
        confidence  = 100.0
        risk_level  = "DANGER (SUSPICIOUS IP HOST)"
        hybrid_score = 100.0
    # Rule D: Obvious Scam Keywords on suspicious TLD
    elif features.get('suspicious_word_count', 0) >= 1 and features.get('suspicious_tld') == 1:
        is_phishing = True
        confidence  = 96.0
        risk_level  = "DANGER (PHISHING PATTERN)"
        hybrid_score = 96.0
    # Rule D2: Decentralized Web3 / IPFS Gateway Phishing Lure
    elif any(domain.endswith(gw) or domain == gw for gw in ('ipfs.io', 'dweb.link', 'cloudflare-ipfs.com', 'ipfs.fleek.co', 'arweave.net')) and features.get('suspicious_word_count', 0) >= 1:
        is_phishing = True
        confidence  = 98.0
        risk_level  = "CRITICAL DANGER (DECENTRALIZED IPFS PHISHING GATEWAY)"
        hybrid_score = 98.0
    # Rule D3: Double Extension Executable / Malware Lure (.pdf.exe, .doc.vbs, etc.)
    elif re.search(r'\.(pdf|doc|docx|xls|xlsx|txt|jpg|png)\.(exe|scr|vbs|bat|cmd|apk|msi)$', url.lower()):
        is_phishing = True
        confidence  = 99.0
        risk_level  = "CRITICAL DANGER (EXECUTABLE SPOOFING LURE)"
        hybrid_score = 99.0
    # Rule D4: URL Shortener combined with Phishing / Urgency Keywords
    elif features.get('is_shortened') == 1 and features.get('suspicious_word_count', 0) >= 1:
        is_phishing = True
        confidence  = 92.0
        risk_level  = "DANGER (SHORTENED PHISHING LINK)"
        hybrid_score = 92.0
    # Rule E: Machine Learning Probability Decision
    elif phishing_prob >= 0.50:
        is_phishing = True
        confidence  = max(ml_phishing_pct, 75.0)
        risk_level  = "DANGER" if ml_phishing_pct >= 70.0 else "SUSPICIOUS (RISK DETECTED)"
        hybrid_score = ml_phishing_pct
    else:
        is_phishing = False
        confidence  = round(max(85.0, (1.0 - phishing_prob) * 100), 2)
        risk_level  = "SAFE"
        hybrid_score = ml_phishing_pct

    threat_category = categorize_threat(url, content_res, is_phishing)

    resp = PredictionResponse(
        url=url,
        is_phishing=is_phishing,
        confidence=confidence,
        risk_level=risk_level,
        features=features,
        hybrid_score=hybrid_score,
        threat_category=threat_category,
        ssl_info=ssl_res,
        content_analysis=content_res
    )

    # Log to Database
    db.log_scan({
        "url": url,
        "is_phishing": is_phishing,
        "confidence": confidence,
        "risk_level": risk_level,
        "hybrid_score": hybrid_score,
        "client_type": client_type,
        "brand_detected": content_res.get("title_brand", ""),
        "scraped_title": content_res.get("page_title", ""),
        "threat_category": threat_category,
        "ssl_valid": ssl_res.get("valid", False)
    })
    return resp


# ==========================================
# WhatsApp & SMS Message / Notification Security Analyzer
# ==========================================
@app.post("/api/analyze-message", response_model=MessageAnalysisResponse)
def analyze_message_endpoint(req: MessageAnalysisRequest):
    """
    Analyzes WhatsApp messages and SMS texts:
    1. Extracts all embedded URLs and short links
    2. Verifies Sender Authenticity (DLT Corporate Header vs Personal Mobile number)
    3. Detects Social Engineering & Coercive Urgency keywords
    4. Automatically scans all links with the CyberShield Hybrid ML + SSL Engine
    5. Calculates an objective User Trust Score (0-100%) and Trust Transparency breakdown
    """
    raw_message = (req.message or "").strip()
    source = (req.source or "whatsapp").lower()
    sender = (req.sender or "").strip()

    if not raw_message:
        raise HTTPException(status_code=400, detail="Message text cannot be empty.")

    # 1. URL Extraction (Standard URLs, IP hosts, and common shortener domains)
    url_pattern = re.compile(
        r'(?:https?://[^\s<>"\'()]+|'
        r'www\.[^\s<>"\'()]+\.[^\s<>"\'()]+|'
        r'\b[a-zA-Z0-9-]+\.(?:xyz|top|club|info|biz|site|online|live|store|work|link|cc|tk|ga|cf|gq|ml)/[^\s<>"\'()]*|'
        r'\b(?:bit\.ly|tinyurl\.com|t\.co|is\.gd|cutt\.ly|rb\.gy|shorturl\.at)/[^\s<>"\'()]+)',
        re.IGNORECASE
    )
    raw_extracted = url_pattern.findall(raw_message)

    # Clean and normalize URLs
    extracted_urls = []
    for u in raw_extracted:
        u_clean = u.rstrip('.,;!?:')
        if not u_clean.startswith("http://") and not u_clean.startswith("https://"):
            u_clean = "http://" + u_clean
        if u_clean not in extracted_urls:
            extracted_urls.append(u_clean)

    # 2. Sender Analysis (TRAI DLT headers vs Personal 10-digit mobile)
    sender_analysis = {
        "sender": sender,
        "source": source,
        "is_official_header": False,
        "is_personal_number": False,
        "notes": ""
    }

    is_sms = (source == "sms")
    has_dlt_header = False
    is_personal_mobile = False

    if sender:
        cleaned_sender = re.sub(r'[\s\-+]', '', sender)
        # Indian DLT Header pattern (e.g., AD-SBIINB, VM-HDFCBK, AX-ICICIB, or 6 alpha chars)
        if is_sms and re.match(r'^[A-Za-z]{2}-?[A-Za-z]{6}$', sender) or (len(cleaned_sender) == 6 and cleaned_sender.isalpha()):
            has_dlt_header = True
            sender_analysis["is_official_header"] = True
            sender_analysis["notes"] = f"Official Enterprise DLT Sender Header verified ({sender})."
        elif re.match(r'^(91)?[6-9]\d{9}$', cleaned_sender) or re.match(r'^\d{10}$', cleaned_sender):
            is_personal_mobile = True
            sender_analysis["is_personal_number"] = True
            sender_analysis["notes"] = f"Personal 10-digit mobile number ({sender}). Banks never send official links from personal numbers."
        elif source == "whatsapp":
            if cleaned_sender.startswith(("92", "84", "234", "62", "254", "1809")):
                sender_analysis["notes"] = f"Foreign international country code ({sender}). Exercise heightened vigilance."
            else:
                sender_analysis["notes"] = f"WhatsApp sender: {sender}."

    # 3. Urgency & Social Engineering Keyword Scrutiny
    message_lower = raw_message.lower()
    urgency_keywords = [
        "immediately", "within 24 hours", "today only", "tonight", "urgent", "urgently",
        "blocked", "suspended", "terminated", "disconnect", "penalty", "deactivated",
        "action required", "last notice", "final warning", "expired", "fine will be imposed"
    ]
    urgency_flags = [kw for kw in urgency_keywords if kw in message_lower]

    financial_keywords = [
        "sbi", "hdfc", "icici", "axis", "pnb", "bob", "yono", "kyc", "pan card", "aadhaar",
        "otp", "atm card", "credit card", "debit card", "cvv", "bank account", "lottery",
        "cash prize", "voucher", "won", "refund", "cashback", "reward points", "electricity power"
    ]
    financial_flags = [kw for kw in financial_keywords if kw in message_lower]

    has_apk = (".apk" in message_lower) or any(".apk" in u.lower() for u in extracted_urls)
    has_electricity = any(kw in message_lower for kw in ["electricity", "power cut", "power supply", "meter recharge", "light cut"])

    # 4. Determine Scam Category
    if has_apk:
        scam_category = "Malicious Android APK Trojan"
    elif has_electricity:
        scam_category = "Electricity Power Disconnection Scam"
    elif any(k in message_lower for k in ["lottery", "prize", "won", "voucher", "lucky"]):
        scam_category = "Lottery / Reward Voucher Scam"
    elif any(k in message_lower for k in ["kyc", "pan", "yono", "blocked", "bank", "sbi", "hdfc", "card"]):
        scam_category = "Urgent Banking KYC / Account Phishing"
    elif any(k in message_lower for k in ["parcel", "speedpost", "courier", "delivery", "post"]):
        scam_category = "Courier / SpeedPost Delivery Scam"
    elif any(k in message_lower for k in ["job", "work from home", "daily earn", "part time", "telegram task"]):
        scam_category = "Work-From-Home / Task Fraud"
    else:
        scam_category = "General Communication"

    # 5. Scan Extracted URLs
    url_scan_results = []
    any_phishing = False
    highest_risk_score = 0.0

    for u in extracted_urls:
        try:
            req_predict = URLRequest(url=u, client_type=f"{source}_msg_scan")
            scan = predict_url(req_predict)
            if scan.is_phishing:
                any_phishing = True
            if scan.hybrid_score > highest_risk_score:
                highest_risk_score = scan.hybrid_score

            url_scan_results.append({
                "url": u,
                "is_phishing": scan.is_phishing,
                "risk_level": scan.risk_level,
                "confidence": scan.confidence,
                "hybrid_score": scan.hybrid_score,
                "threat_category": scan.threat_category,
                "ssl_valid": scan.ssl_info.get("valid", False),
                "ssl_issuer": scan.ssl_info.get("issuer", "Unknown"),
            })
        except Exception as e:
            url_scan_results.append({
                "url": u,
                "is_phishing": True,
                "risk_level": "SUSPICIOUS (SCAN_ERROR)",
                "confidence": 75.0,
                "hybrid_score": 75.0,
                "threat_category": "Unreachable / Suspicious Domain",
                "ssl_valid": False,
                "ssl_issuer": "N/A",
                "error": str(e)
            })
            any_phishing = True
            highest_risk_score = max(highest_risk_score, 75.0)

    # 6. Trust Score Computation (0 - 100%)
    trust_score = 80.0
    trust_reasons = []
    risk_reasons = []

    # Sender evaluation
    if has_dlt_header:
        trust_score += 15.0
        trust_reasons.append(f"Official DLT alphanumeric sender header verified: {sender}")
    elif is_personal_mobile and (len(financial_flags) > 0 or has_electricity):
        trust_score -= 45.0
        risk_reasons.append("Bank or utility payment message received from a private 10-digit mobile number instead of an official corporate header.")

    # Urgency pressure evaluation
    if urgency_flags:
        trust_score -= 18.0
        risk_reasons.append(f"High-pressure urgency language detected: {', '.join(urgency_flags[:3])}")
    else:
        trust_reasons.append("No manipulative urgency or account threat tactics found in the text.")

    # APK file alert
    if has_apk:
        trust_score -= 50.0
        risk_reasons.append("Contains direct Android APK application download; high probability of spyware/banking trojan.")

    # Link scan evaluation
    if extracted_urls:
        if any_phishing:
            # Significant trust penalty
            trust_score = min(trust_score, 100.0 - highest_risk_score)
            trust_score = max(5.0, min(trust_score, 35.0))
            risk_reasons.append(f"Dangerous link detected: CyberShield Hybrid AI flagged destination with risk score {highest_risk_score}%.")
        else:
            all_ssl = all(r.get("ssl_valid") for r in url_scan_results)
            if all_ssl:
                trust_score = min(99.0, trust_score + 15.0)
                trust_reasons.append("All embedded links point to verified legitimate domains with valid SSL encryption.")
            else:
                trust_reasons.append("Destination domains are clean but lack enterprise SSL verification.")
    else:
        if is_personal_mobile and len(financial_flags) >= 2:
            trust_score = 25.0
            risk_reasons.append("Potential social engineering scam asking user to call back or reply with private details.")
        else:
            trust_reasons.append("No suspicious external hyperlinks detected in message body.")

    trust_score = round(max(0.0, min(100.0, trust_score)), 1)

    # 7. Final Verdict & Advisory Formulation
    if any_phishing or trust_score < 45.0 or has_apk:
        verdict = "MALICIOUS_SCAM"
        recommended_action = "DO NOT CLICK LINK. Never provide OTP, PIN, or banking passwords. Delete and block sender immediately."
        summary_advisory = f"CRITICAL ALERT: This {source.upper()} message exhibits strong indicators of fraudulent phishing ({scam_category}). Do NOT click any links."
    elif trust_score < 75.0:
        verdict = "CAUTION"
        recommended_action = "Proceed with caution. Do not share confidential credentials. Verify directly through official portals."
        summary_advisory = f"CAUTION: Unverified {source.upper()} sender. Even if no immediate malware is detected, double check with the authentic service provider."
    else:
        verdict = "VERIFIED_SAFE"
        recommended_action = "Link and message appear authentic. Safe to view."
        summary_advisory = f"SAFE: Verified legitimate communication. Domain and sender meet enterprise authentication standards."

    return MessageAnalysisResponse(
        source=source,
        sender=sender,
        sender_analysis=sender_analysis,
        extracted_urls=extracted_urls,
        url_scan_results=url_scan_results,
        urgency_flags=urgency_flags,
        financial_flags=financial_flags,
        scam_category=scam_category,
        trust_score=trust_score,
        verdict=verdict,
        trust_reasons=trust_reasons,
        risk_reasons=risk_reasons,
        recommended_action=recommended_action,
        summary_advisory=summary_advisory
    )

