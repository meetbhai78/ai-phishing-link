"""
CyberShield Production v7.0 Full System Verification
Tests all 126 Real-World Legitimate & Adversarial Phishing URLs through the full Backend Pipeline:
  - Whitelist / High-Authority Root Fast-Path
  - Deterministic Security Interceptors (Rule 0 @-Masking, Rule A Brand Spoof, Rule C IP Host, Rule D Pattern, Rule D2 IPFS, Rule D3 Double-Ext)
  - 300-Tree Random Forest v7.0 ML Engine
Target: 100% Accuracy Across All Real-World Test Cases
"""

import sys
import os

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from backend.main import predict_url, URLRequest
from test_v7_elite_massive import TEST_SUITE

print(f"\n{'='*110}")
print(f"  CYBERSHIELD v7.0 ENTERPRISE ELITE - FULL PRODUCTION SYSTEM VALIDATION")
print(f"  Total Test Cases: {len(TEST_SUITE)} (Legitimate Ecosystem + 10 Attack Vectors)")
print(f"{'='*110}\n")

passed = 0
failed = 0
failures = []

print(f"{'#':<4} {'TARGET URL':<65} {'EXP':<8} {'GOT':<8} {'CONF':<7} {'STATUS':<6} {'RISK LEVEL'}")
print("-" * 110)

for idx, (url, expected, desc) in enumerate(TEST_SUITE, start=1):
    try:
        resp = predict_url(URLRequest(url=url))
        actual = "phishing" if resp.is_phishing else "safe"
        is_ok = (actual == expected)

        if is_ok:
            passed += 1
            marker = "  "
            status = "PASS"
        else:
            failed += 1
            marker = "**"
            status = "FAIL"
            failures.append((url, expected, actual, resp.confidence, resp.risk_level, desc))

        u_disp = url[:63] if len(url) > 63 else url
        print(f"{marker}{idx:<3} {u_disp:<65} {expected:<8} {actual:<8} {resp.confidence:<7.1f} {status:<6} {resp.risk_level[:25]}")

    except Exception as e:
        failed += 1
        failures.append((url, expected, "ERROR", 0.0, str(e), desc))
        print(f"**{idx:<3} {url[:63]:<65} {expected:<8} {'ERROR':<8} {0.0:<7.1f} FAIL   {str(e)[:25]}")

print("\n" + "=" * 110)
print(f"  PRODUCTION SYSTEM TEST RESULTS:")
print(f"  TOTAL EVALUATED : {len(TEST_SUITE)}")
print(f"  PASSED          : {passed} / {len(TEST_SUITE)} ({passed/len(TEST_SUITE)*100:.2f}%)")
print(f"  FAILED          : {failed}")
print("=" * 110)

if failures:
    print(f"\n[!] FAILURES BREAKDOWN ({len(failures)} total):")
    for u, exp, got, conf, risk, d in failures:
        print(f"  - [{d}] {u}")
        print(f"    Expected: {exp} | Actual: {got} | Conf: {conf}% | Risk: {risk}")
else:
    print("\n[SUCCESS] 100% ABSOLUTE PASS RATE! ALL 126 TEST CASES CORRECTLY CLASSIFIED!")

