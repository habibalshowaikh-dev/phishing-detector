# Run inside the backend folder:  python metrics.py
import pandas as pd
import torch
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support
from transformers import DistilBertTokenizer, DistilBertForSequenceClassification

MODEL_DIR = "../models/phishing_distilbert"
tokenizer = DistilBertTokenizer.from_pretrained(MODEL_DIR)
model = DistilBertForSequenceClassification.from_pretrained(MODEL_DIR)
model.eval()

df = pd.read_csv("../dataset/val.csv")
texts = df["text"].astype(str).tolist()
predictions = []
with torch.no_grad():
    for i in range(0, len(texts), 32):
        batch = tokenizer(texts[i:i + 32], return_tensors="pt", truncation=True,
                          padding=True, max_length=256)
        predictions += model(**batch).logits.argmax(dim=-1).tolist()
        print(f"{len(predictions)}/{len(texts)}", end="\r")

tn, fp, fn, tp = confusion_matrix(df["label"], predictions, labels=[0, 1]).ravel()
p, r, f1, _ = precision_recall_fscore_support(df["label"], predictions, average="binary")
print(f"\nTrue Negative={tn}  False Positive={fp}  False Negative={fn}  True Positive={tp}")
print(f"Precision={p:.4f}  Recall={r:.4f}  F1={f1:.4f}")