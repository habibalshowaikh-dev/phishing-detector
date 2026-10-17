import requests
import json
import warnings

# Hide the self-signed certificate warning
warnings.filterwarnings("ignore")

# ---------- CONFIGURATION ----------
API_URL = "https://localhost:5000/api/v1/analyze"
HEALTH_URL = "https://localhost:5000/health"

# ---------- TEST CASES ----------
# Format: (Test Name, sender, subject, body, expected_category)
test_cases = [
    # --- Obvious Phishing ---
    ("Phishing - Prize", "winner@fake.com", "You won $1M", "Click here to claim your prize", "DANGEROUS"),
    ("Phishing - Threat", "security@fake-bank.com", "Account suspended", "Verify your identity immediately", "DANGEROUS"),
    ("Phishing - Crypto", "crypto@scam.com", "Bitcoin alert", "Send 1 bitcoin to this wallet to double it", "DANGEROUS"),
    
    # --- Obvious Legitimate ---
    ("Legit - Meeting", "boss@company.com", "Meeting", "Let's meet tomorrow at 3 PM in room 204", "SAFE"),
    ("Legit - Order", "orders@amazon.com", "Order shipped", "Your package will arrive on Tuesday", "SAFE"),
    ("Legit - Casual", "friend@gmail.com", "Weekend", "Are we still playing football on Saturday?", "SAFE"),
    
    # --- Edge Cases ---
    ("Edge - Short Phishing", "spam@fake.com", "Hi", "Click now", "DANGEROUS"),
    ("Edge - Short Legit", "friend@email.com", "Hey", "See you at 5", "SAFE"),
    ("Edge - Legit URL", "noreply@github.com", "Repo link", "Here is the link: https://github.com/example", "SAFE"),
]

# ---------- RUN TESTS ----------
print("=" * 60)
print("STARTING API TESTS")
print("=" * 60)

passed = 0
failed = 0

for i, test in enumerate(test_cases, 1):
    name = test[0]
    sender = test[1]
    subject = test[2]
    body = test[3]
    expected = test[4]

    # Build the request payload
    payload = {
        "sender": sender,
        "subject": subject,
        "body": body
    }

    try:
        # Send POST request (verify=False is needed for self-signed cert)
        response = requests.post(API_URL, json=payload, verify=False, timeout=5)
        
        # Parse JSON response
        data = response.json()
        risk_score = data.get("risk_score", -1)

        # Determine actual category
        if risk_score > 66:
            actual = "DANGEROUS"
        elif risk_score <= 33:
            actual = "SAFE"
        else:
            actual = "SUSPICIOUS"

        # Check if it passed
        if actual == expected:
            print(f"[PASS] {name} | Score: {risk_score} | Expected: {expected}")
            passed += 1
        else:
            print(f"[FAIL] {name} | Score: {risk_score} | Expected: {expected}, Got: {actual}")
            failed += 1

    except Exception as e:
        print(f"[ERROR] {name} | Failed to connect: {e}")
        failed += 1

# ---------- TEST HEALTH CHECK ----------
print("-" * 60)
try:
    response = requests.get(HEALTH_URL, verify=False, timeout=5)
    if response.status_code == 200:
        print("[PASS] Health Check Endpoint")
        passed += 1
    else:
        print(f"[FAIL] Health Check | Status: {response.status_code}")
        failed += 1
except Exception as e:
    print(f"[ERROR] Health Check | {e}")
    failed += 1

# ---------- SUMMARY ----------
print("=" * 60)
print("TEST SUMMARY")
print("=" * 60)
print(f"Total Tests: {passed + failed}")
print(f"Passed: {passed}")
print(f"Failed: {failed}")
print(f"Accuracy: {(passed / (passed + failed)) * 100:.1f}%")
print("=" * 60)