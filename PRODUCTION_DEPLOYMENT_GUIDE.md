# 🌐 CyberShield AI — World-Level Production Deployment Guide
## Enterprise High-Availability Architecture | 15-Year Cybersecurity Veteran Standard

CyberShield AI is an enterprise-grade phishing detection and real-time cyber threat intelligence ecosystem. Engineered to defend against sophisticated state-sponsored and automated Phishing-as-a-Service (PhaaS) kits (such as EvilProxy, Modlishka, Caffeine, and Greatness), it combines deterministic fast-path security heuristics with a 300-estimator Random Forest ensemble trained over a **1.62-million URL balanced corpus**.

---

## 🏗️ 5-Layer Defense-in-Depth Architecture

```
Incoming Request (Browser Extension / Flutter Mobile / REST Client)
                          │
                          ▼
┌────────────────────────────────────────────────────────┐
│  Layer 1: Adversarial Sanitizer & Canonical Pre-Parser │
│  • Unicode NFKC Normalization (Strips bidi/invisible)  │
│  • RFC 3986 Host Extraction & Trailing-dot cleansing   │
│  • DWord/Hex/Octal IP Host Decoding                    │
└─────────────────────────┬──────────────────────────────┘
                          │
                          ▼
┌────────────────────────────────────────────────────────┐
│  Layer 2: High-Authority Root Whitelist (Sub-ms Pass)  │
│  • 100+ Curated Global Entities (Google, Microsoft,   │
│    PayPal, Amazon, Indian Banks, Universities)         │
│  • Strict Anti-Bypass Guard (Disabled if '@' present)  │
└─────────────────────────┬──────────────────────────────┘
                          │ (If not whitelisted)
                          ▼
┌────────────────────────────────────────────────────────┐
│  Layer 3: Deterministic Security Interceptors (Rules) │
│  • Rule 0: RFC 3986 '@' Credential Masking Intercept   │
│  • Rule A: Target Brand Impersonation / Spoofing Engine│
│  • Rule C: Direct IP Host / DWord / Hex Host Detection │
│  • Rule D: Scam Keywords + APWG/Spamhaus Abused TLDs   │
│  • Rule D2: Decentralized IPFS/Web3 Gateway Lure Intercept│
│  • Rule D3: Double Extension Executable Spoof (.pdf.exe)│
└─────────────────────────┬──────────────────────────────┘
                          │ (If heuristics pass)
                          ▼
┌────────────────────────────────────────────────────────┐
│  Layer 4: 38-Dimensional Feature Extraction Engine     │
│  • Shannon Entropy (URL, Domain, Path)                 │
│  • Token length dispersion, vowel-to-consonant ratios  │
│  • HTTPS verification, structural delimiters, ratios   │
└─────────────────────────┬──────────────────────────────┘
                          │
                          ▼
┌────────────────────────────────────────────────────────┐
│  Layer 5: Enterprise Random Forest ML Model v7.0       │
│  • 300 Decision Trees | max_depth=32 | min_leaf=2      │
│  • Trained on 1,624,770 Balanced Real-World URLs       │
│  • 98.81% Holdout Accuracy | 99.82% Precision          │
│  • Output: Calibrated Probability Risk Score [0.0-1.0] │
└─────────────────────────┬──────────────────────────────┘
                          │
                          ▼
                 Real-Time Response
          (Inference Latency: < 12ms)
```

---

## 🚀 Deployment Options (Global / Production Level)

### Option 1: Docker Container Deployment (Recommended for Cloud)

The repository includes an optimized multi-architecture `Dockerfile` based on `python:3.11-slim` with a non-root security context and container health checks.

```bash
# 1. Build the production Docker image
docker build -t cybershield-api:latest .

# 2. Run the container on port 8000
docker run -d \
  --name cybershield-prod \
  -p 8000:8000 \
  -e ENVIRONMENT=production \
  -e PORT=8000 \
  --restart unless-stopped \
  cybershield-api:latest

# 3. Verify health status
curl -f http://localhost:8000/health
```

---

### Option 2: Docker Compose (1-Click Local or Cloud VPS)

```bash
# Start the full stack in detached mode
docker-compose up -d

# View real-time container logs
docker-compose logs -f
```

---

### Option 3: Direct Linux Server Deployment (Ubuntu / Debian + Systemd)

On an AWS EC2, DigitalOcean Droplet, Linode, or GCP Compute Engine instance:

```bash
# 1. Update and install Python & virtualenv
sudo apt update && sudo apt install -y python3-pip python3-venv git curl

# 2. Clone repository & create virtual environment
git clone <YOUR_REPO_URL> /opt/cybershield
cd /opt/cybershield
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 3. Create Systemd Service for 24/7 background operation
sudo nano /etc/systemd/system/cybershield.service
```

Add the following configuration:
```ini
[Unit]
Description=CyberShield AI Production API Engine
After=network.target

[Service]
User=ubuntu
WorkingDirectory=/opt/cybershield
ExecStart=/opt/cybershield/venv/bin/python run_server.py
Restart=always
RestartSec=5
Environment=ENVIRONMENT=production
Environment=PORT=8000

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl daemon-reload
sudo systemctl enable cybershield
sudo systemctl start cybershield
sudo systemctl status cybershield
```

---

### Option 4: 1-Click Serverless PaaS (Render / Railway / Google Cloud Run)

* **Google Cloud Run**:
  ```bash
  gcloud run deploy cybershield --source . --port 8000 --allow-unauthenticated
  ```
* **Render / Railway**:
  * Set Build Command: `pip install -r requirements.txt`
  * Set Start Command: `python run_server.py`
  * Set Health Check Path: `/health`

---

## 🔒 Production Security Hardening Checklist

1. **Firewall & Reverse Proxy**:
   * Terminate SSL/TLS at Nginx or Cloudflare using a Let's Encrypt certificate.
   * Forward traffic to `http://127.0.0.1:8000`.
2. **CORS Policy**:
   * In `backend/main.py`, replace `allow_origins=["*"]` with your specific frontend domain or extension ID if restricting public browser access.
3. **Database Dual Logging**:
   * MongoDB Atlas for centralized cloud threat analytics.
   * Automatic graceful fallback to local SQLite (`backend/scans.db`) with zero downtime if internet connectivity to MongoDB Atlas is interrupted.

---

## 📡 Live Production API Specification

| Endpoint | Method | Purpose | Typical Latency |
| :--- | :---: | :--- | :---: |
| `/predict` | `POST` | Core URL threat classification | **< 12ms** |
| `/api/analyze-message` | `POST` | Smishing & WhatsApp social engineering analysis | **< 15ms** |
| `/health` | `GET` | Container / Kubernetes liveness probe | **< 2ms** |
| `/ready` | `GET` | Readiness probe (ensures model loaded in RAM) | **< 2ms** |
| `/api/stats` | `GET` | Live telemetry stats for web dashboard | **< 5ms** |
| `/docs` | `GET` | OpenAPI / Interactive Swagger UI documentation | — |

---

## 🧪 Verification Battery Performance

* **Corpus Scale**: 1,624,770 Balanced URLs
* **Validation Accuracy**: **98.81%** (Holdout validation set)
* **Precision**: **99.82%** (Near-zero false alarms)
* **Real-World Test Suite**: **126 / 126 Passed (100.0%)**

