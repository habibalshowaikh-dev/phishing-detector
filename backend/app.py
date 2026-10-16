# ============================================================
# PHISHING EMAIL DETECTOR - FLASK API
# Receives email data and returns a phishing risk score (0-100).
# ============================================================

# ---------- IMPORTS ----------
from flask import Flask, request, jsonify
import torch
import math
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification


# ---------- CONFIGURATION ----------
MODEL_DIR = "../models/phishing_distilbert"
MAX_LENGTH = 256
PORT = 5000


# ---------- LOAD MODEL AT STARTUP ----------
print("Loading model...")
tokenizer = DistilBertTokenizer.from_pretrained(MODEL_DIR)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()
print("Model loaded")


# ---------- CREATE FLASK APP ----------
app = Flask(__name__)


# ---------- PREDICTION FUNCTION ----------
def predict_risk(email_text):
    # Tokenize
    inputs = tokenizer(
        email_text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=MAX_LENGTH,
    )

    # Run model
    outputs = model(**inputs)
    raw_scores = outputs.logits

    # Extract scores
    phishing_score = raw_scores[0][1].item()
    legit_score = raw_scores[0][0].item()

    # Softmax
    exp_phishing = math.exp(phishing_score)
    exp_legit = math.exp(legit_score)
    total = exp_phishing + exp_legit
    phishing_probability = exp_phishing / total

    # Convert to 0-100
    risk_score = int(phishing_probability * 100)

    return risk_score


# ---------- EXPLANATION FUNCTION ----------
def generate_explanation(email_text, risk_score):
    explanations = []
    text_lower = email_text.lower()

    if risk_score > 66:
        explanations.append("High phishing probability detected.")
    elif risk_score > 33:
        explanations.append("Some suspicious patterns detected.")

    if "click" in text_lower:
        explanations.append("Contains the word 'click'.")
    if "link" in text_lower:
        explanations.append("Contains the word 'link'.")
    if "verify" in text_lower:
        explanations.append("Asks to verify something.")
    if "confirm" in text_lower:
        explanations.append("Asks to confirm something.")
    if "urgent" in text_lower:
        explanations.append("Uses urgent language.")
    if "immediately" in text_lower:
        explanations.append("Uses urgent language (immediately).")
    if "password" in text_lower:
        explanations.append("Mentions password.")
    if "bank" in text_lower:
        explanations.append("Mentions bank.")
    if "account" in text_lower:
        explanations.append("Mentions account.")
    if "won" in text_lower:
        explanations.append("Mentions winning something.")
    if "prize" in text_lower:
        explanations.append("Mentions a prize.")
    if "free" in text_lower:
        explanations.append("Mentions something free.")
    if email_text.count("!") > 3:
        explanations.append("Contains excessive exclamation marks.")

    if len(explanations) == 0:
        explanations.append("No obvious suspicious elements found.")

    return " ".join(explanations)


# ---------- API ENDPOINT ----------
@app.route('/api/v1/analyze', methods=['POST'])
def analyze():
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

    return jsonify({
        "risk_score": risk_score,
        "explanation": explanation,
        "sender": sender,
        "subject": subject,
        "status": "success",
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
    print(f"Starting server on http://localhost:{PORT}")
    print("Press Ctrl+C to stop")
    app.run(host='0.0.0.0', port=PORT, debug=True)