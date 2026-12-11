# Run inside the backend folder:  python calibrate.py
# Finds a "temperature" T that makes the model's scores less extreme / more honest.
import pandas as pd
import torch
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification

MODEL_DIR = "../models/phishing_distilbert"

tokenizer = DistilBertTokenizer.from_pretrained(MODEL_DIR)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()

df = pd.read_csv("../dataset/val.csv")
texts = df["text"].astype(str).tolist()
labels = torch.tensor(df["label"].tolist())

all_logits = []
with torch.no_grad():
    for i in range(0, len(texts), 32):
        batch = tokenizer(texts[i:i + 32], return_tensors="pt", truncation=True,
                          padding=True, max_length=256)
        all_logits.append(model(**batch).logits)
        print(f"{min(i + 32, len(texts))}/{len(texts)}", end="\r")
logits = torch.cat(all_logits)

loss_fn = torch.nn.CrossEntropyLoss()
temperatures = [x / 10 for x in range(5, 101)]  # 0.5 to 10.0
best_t = min(temperatures, key=lambda t: loss_fn(logits / t, labels).item())
print(f"\nBest temperature T = {best_t}")
with open("temperature.txt", "w") as f:
    f.write(str(best_t))
print("Saved to temperature.txt")

for name, t in [("Before", 1.0), ("After", best_t)]:
    p = torch.softmax(logits / t, dim=-1)[:, 1]
    middle = ((p >= 0.02) & (p <= 0.98)).sum().item()
    wrong = ((p > 0.5).long() != labels).sum().item()
    print(f"{name}: loss={loss_fn(logits / t, labels).item():.4f}  "
          f"scores between 2 and 98: {middle}  wrong answers: {wrong}")