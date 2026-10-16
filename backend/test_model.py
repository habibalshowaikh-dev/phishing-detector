import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification

# ---------- PART 1: Configuration ----------
MODEL_DIR = "../models/phishing_distilbert"
MAX_LENGTH = 256

# ---------- PART 2: Load model and tokenizer ----------
print("=" * 60)
print("LOADING TRAINED MODEL")
print("=" * 60)

tokenizer = DistilBertTokenizer.from_pretrained(MODEL_DIR)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_DIR)

model.eval()

print("Model loaded successfully")
print(f"Model location: {MODEL_DIR}")

# ---------- PART 3: Predict function ----------
def predict(email_text):
    inputs = tokenizer(
        email_text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=MAX_LENGTH,
    )

    with torch.no_grad():
        outputs = model(**inputs)

    probabilities = torch.nn.functional.softmax(outputs.logits, dim=-1)

    legit_prob = probabilities[0][0].item()
    phishing_prob = probabilities[0][1].item()

    risk_score = int(phishing_prob * 100)

    return risk_score, legit_prob, phishing_prob

# ---------- PART 4: Interpret result ----------
def classify(risk_score):
    if risk_score <= 33:
        return "SAFE (green)"
    elif risk_score <= 66:
        return "SUSPICIOUS (yellow)"
    else:
        return "DANGEROUS (red)"

# ---------- PART 5: Test cases ----------
test_emails = [
    {
        "name": "Obvious phishing #1",
        "expected": "DANGEROUS",
        "text": "Congratulations! You've won $1,000,000. Click here to claim your prize immediately!",
    },
    {
        "name": "Obvious phishing #2",
        "expected": "DANGEROUS",
        "text": "Your account has been suspended. Verify your identity within 24 hours or lose access permanently. Click: http://bit.ly/fake-verify",
    },
    {
        "name": "Obvious phishing #3",
        "expected": "DANGEROUS",
        "text": "URGENT: Unauthorized login attempt detected from Russia. Confirm your password now to secure your account.",
    },
    {
        "name": "Obvious legit #1",
        "expected": "SAFE",
        "text": "Hi team, just a reminder that our meeting is at 3 PM tomorrow in room 204.",
    },
    {
        "name": "Obvious legit #2",
        "expected": "SAFE",
        "text": "Your Amazon order #123-456 has shipped and will arrive Tuesday.",
    },
    {
        "name": "Obvious legit #3",
        "expected": "SAFE",
        "text": "Thanks for your email. I'll review the document and get back to you by Friday.",
    },
    {
        "name": "Short phishing",
        "expected": "DANGEROUS",
        "text": "Click here now!",
    },
    {
        "name": "Short legit",
        "expected": "SAFE",
        "text": "See you at 5.",
    },
    {
        "name": "Legit with URL",
        "expected": "SAFE",
        "text": "Here's the GitHub repo we discussed: https://github.com/example/project",
    },
    {
        "name": "Phishing with broken grammar",
        "expected": "DANGEROUS",
        "text": "Dear customer you must to verify account now before it is close by bank please click link",
    },
]

# ---------- PART 6: Run predictions ----------
print("\n" + "=" * 60)
print("RUNNING TEST PREDICTIONS")
print("=" * 60)

correct = 0
total = len(test_emails)

for i, email in enumerate(test_emails, 1):
    risk_score, legit_prob, phishing_prob = predict(email["text"])
    verdict = classify(risk_score)
    expected = email["expected"]

    # Determine actual category
    if risk_score > 66:
        actual_category = "DANGEROUS"
    elif risk_score <= 33:
        actual_category = "SAFE"
    else:
        actual_category = "SUSPICIOUS"

    # Determine match
    if actual_category == expected:
        match = "OK"
        correct = correct + 1
    else:
        match = "FAIL"

    # Print the result
    print(f"\n[{i}] {email['name']}")
    print(f"    Text: {email['text'][:80]}")
    print(f"    Risk score: {risk_score}/100")
    print(f"    Verdict: {verdict}")
    print(f"    Expected: {expected}    Actual: {actual_category}    {match}")

# ---------- PART 7: Summary ----------
print("\n" + "=" * 60)
print("TEST SUMMARY")
print("=" * 60)
print(f"Correct predictions: {correct}/{total}")
print(f"Accuracy on test set: {correct/total*100:.1f}%")

print("\n" + "=" * 60)
print("TESTING COMPLETE")
print("=" * 60)