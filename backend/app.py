# ============================================================
# PHISHING EMAIL DETECTOR - FLASK API
# Receives email data and returns a phishing risk score (0-100).
# ============================================================

# ---------- IMPORTS ----------
from flask import Flask, request, jsonify
from flask_cors import CORS
import torch
import time
import os
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification


# ---------- CONFIGURATION ----------
MODEL_DIR = "../models/phishing_distilbert"
MAX_LENGTH = 256
PORT = 5000
MAX_INPUT_CHARS = 5000

# Temperature made by calibrate.py (1.0 means no change)
TEMPERATURE = 1.0
if os.path.exists("temperature.txt"):
    with open("temperature.txt") as f:
        TEMPERATURE = float(f.read())
print(f"Using temperature: {TEMPERATURE}")


# ---------- LOAD MODEL AT STARTUP ----------
print("Loading model...")
tokenizer = DistilBertTokenizer.from_pretrained(MODEL_DIR)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()
print("Model loaded")


# ---------- WARM-UP MODEL ----------
print("Warming up model...")
warmup_inputs = tokenizer(
    "warmup",
    return_tensors="pt",
    truncation=True,
    padding=True,
    max_length=MAX_LENGTH,
)
warmup_output = model(**warmup_inputs)
print("Model ready")


# ---------- CREATE FLASK APP ----------
app = Flask(__name__)
CORS(app)

# ---------- PREDICTION FUNCTION ----------
def predict_risk(email_text):
    # Cap the input length (safety)
    if len(email_text) > MAX_INPUT_CHARS:
        email_text = email_text[:MAX_INPUT_CHARS]

    # Tokenize
    inputs = tokenizer(
        email_text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=MAX_LENGTH,
    )

    # Run model
    with torch.no_grad():
        outputs = model(**inputs)

    # Soften over-confident scores, then convert to 0-100
    probabilities = torch.softmax(outputs.logits / TEMPERATURE, dim=-1)
    risk_score = int(round(probabilities[0][1].item() * 100))

    return risk_score


# ---------- EXPLANATION FUNCTION (for-loop version) ----------
def generate_explanation(email_text, risk_score):
    explanations = []
    text_lower = email_text.lower()

    # Rule 1 — Score-based
    if risk_score > 66:
        explanations.append("High phishing probability detected.")
    elif risk_score > 33:
        explanations.append("Some suspicious patterns detected.")

    # Rule 2 — Call-to-action words
    action_words = ["click", "link", "here", "open", "download", "attach"]
    for word in action_words:
        if word in text_lower:
            explanations.append("Contains the word '" + word + "'.")
            break

    # Rule 3 — Verification words
    verify_words = ["verify", "confirm", "validate", "authenticate", "update"]
    for word in verify_words:
        if word in text_lower:
            explanations.append("Asks to " + word + " something.")
            break

    # Rule 4 — Urgency words
    urgency_words = ["urgent", "immediately", "asap", "now", "expires", "expire", "deadline", "limited", "hurry"]
    for word in urgency_words:
        if word in text_lower:
            explanations.append("Uses urgent or time-pressured language.")
            break

    # Rule 5 — Sensitive information
    sensitive_words = ["password", "bank", "account", "login", "credit", "ssn", "pin", "wallet"]
    for word in sensitive_words:
        if word in text_lower:
            explanations.append("Requests or mentions sensitive information.")
            break

    # Rule 6 — Threats
    threat_words = ["suspend", "suspended", "locked", "unauthorized", "alert", "warning", "restricted"]
    for word in threat_words:
        if word in text_lower:
            explanations.append("Uses threatening or alarming language.")
            break

    # Rule 7 — Money/prizes
    money_words = ["won", "winner", "prize", "million", "free", "cash", "reward", "claim", "refund", "gift", "selected", "lucky", "bonus"]
    for word in money_words:
        if word in text_lower:
            explanations.append("Mentions money, prizes, or unexpected rewards.")
            break

    # Rule 8 — Financial terms
    finance_words = ["payment", "invoice", "wire", "transfer", "tax", "irs", "transaction", "billing"]
    for word in finance_words:
        if word in text_lower:
            explanations.append("Uses financial or billing terminology.")
            break

    # Rule 9 — Crypto
    crypto_words = ["bitcoin", "crypto", "ethereum", "blockchain"]
    for word in crypto_words:
        if word in text_lower:
            explanations.append("Mentions cryptocurrency.")
            break

    # Rule 10 — Excessive exclamation marks
    if email_text.count("!") > 3:
        explanations.append("Contains excessive exclamation marks.")

    # Rule 11 — ALL CAPS words
    words = email_text.split()
    caps_count = 0
    for word in words:
        if word.isupper() and len(word) > 2:
            caps_count = caps_count + 1
    if caps_count > 2:
        explanations.append("Contains many capitalized words.")

    # Fallback
    if len(explanations) == 0:
        explanations.append("No obvious suspicious elements found.")

    return " ".join(explanations)


# ---------- API ENDPOINT ----------
@app.route('/api/v1/analyze', methods=['POST'])
def analyze():
    start_time = time.time()

    data = request.get_json()

    if data is None:
        return jsonify({"error": "Invalid JSON body"}), 400

    sender = data.get('sender', '')
    subject = data.get('subject', '')
    body = data.get('body', '')

    if sender == '':
        return jsonify({"error": "Field 'sender' is required"}), 400
    if subject == '' and body == '':
        return jsonify({"error": "At least 'subject' or 'body' is required"}), 400

    full_text = subject + " " + body

    try:
        risk_score = predict_risk(full_text)
    except Exception as e:
        return jsonify({"error": "Prediction failed: " + str(e)}), 500

    try:
        explanation = generate_explanation(full_text, risk_score)
    except Exception:
        explanation = "Explanation unavailable."

    end_time = time.time()
    response_time_ms = int((end_time - start_time) * 1000)

    return jsonify({
        "risk_score": risk_score,
        "explanation": explanation,
        "sender": sender,
        "subject": subject,
        "status": "success",
        "response_time_ms": response_time_ms,
    }), 200


# ---------- HEALTH CHECK ----------
@app.route('/health', methods=['GET'])
def health():
    return jsonify({
        "status": "healthy",
        "service": "phishing-detector-api",
        "version": "1.0",
    }), 200


# ---------- START SERVER ----------
if __name__ == '__main__':
    print(f"Starting server on https://localhost:{PORT}")
    print("Press Ctrl+C to stop")
    app.run(host='0.0.0.0', port=PORT, debug=True, ssl_context=('cert.pem', 'key.pem'))