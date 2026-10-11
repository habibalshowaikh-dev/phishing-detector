import pandas as pd
import torch
import numpy as np
from torch.utils.data import Dataset
from transformers import (
    DistilBertTokenizer,
    DistilBertForSequenceClassification,
    Trainer,
    TrainingArguments,
)
import os

# ---------- PART 1: Configuration ----------
TRAIN_PATH = "../dataset/train.csv"
VAL_PATH = "../dataset/val.csv"
MODEL_NAME = "distilbert-base-uncased"
OUTPUT_DIR = "./results"
SAVED_MODEL_DIR = "../models/phishing_distilbert"
MAX_LENGTH = 256
TEST_MODE = False
TEST_SAMPLES = 1000

# ---------- PART 2: Load dataset ----------
print("=" * 50)
print("LOADING DATA")
print("=" * 50)

if not os.path.exists(TRAIN_PATH) or not os.path.exists(VAL_PATH):
    print("ERROR: train.csv or val.csv not found")
    print("Make sure Day 3 preprocessing was completed")
    exit(1)

train_df = pd.read_csv(TRAIN_PATH)
val_df = pd.read_csv(VAL_PATH)

# ---------- PART 3: Test mode subset ----------
if TEST_MODE:
    print(f"TEST MODE: Using only {TEST_SAMPLES} samples for speed")
    train_df = train_df.sample(n=TEST_SAMPLES, random_state=42).reset_index(drop=True)
    val_df = val_df.sample(n=min(200, len(val_df)), random_state=42).reset_index(drop=True)

print(f"Training rows: {len(train_df)}")
print(f"Validation rows: {len(val_df)}")
print(f"Train label distribution:")
print(train_df['label'].value_counts())

# ---------- PART 4: Load tokenizer ----------
print("\n" + "=" * 50)
print("LOADING TOKENIZER")
print("=" * 50)

tokenizer = DistilBertTokenizer.from_pretrained(MODEL_NAME)
print(f"Loaded tokenizer: {MODEL_NAME}")

# ---------- PART 5: Tokenize ----------
print("\n" + "=" * 50)
print("TOKENIZING")
print("=" * 50)

train_encodings = tokenizer(
    train_df['text'].astype(str).tolist(),
    truncation=True,
    padding=True,
    max_length=MAX_LENGTH,
)

val_encodings = tokenizer(
    val_df['text'].astype(str).tolist(),
    truncation=True,
    padding=True,
    max_length=MAX_LENGTH,
)

print("Tokenization complete")

# ---------- PART 6: Create PyTorch Dataset ----------
class PhishingDataset(Dataset):
    def __init__(self, encodings, labels):
        self.encodings = encodings
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, idx):
        item = {}
        for key, val in self.encodings.items():
            item[key] = torch.tensor(val[idx])
        item['labels'] = torch.tensor(self.labels[idx])
        return item

train_dataset = PhishingDataset(train_encodings, train_df['label'].tolist())
val_dataset = PhishingDataset(val_encodings, val_df['label'].tolist())

print("Created PyTorch datasets")

# ---------- PART 7: Load model ----------
print("\n" + "=" * 50)
print("LOADING MODEL")
print("=" * 50)

model = DistilBertForSequenceClassification.from_pretrained(
    MODEL_NAME,
    num_labels=2,
)
print("Loaded model with 2 output labels")

# ---------- PART 8: Define evaluation metrics ----------
def compute_metrics(eval_pred):
    raw_scores = eval_pred[0]
    true_labels = eval_pred[1]

    predicted_labels = []
    for row in raw_scores:
        if row[0] > row[1]:
            predicted_labels.append(0)
        else:
            predicted_labels.append(1)

    correct = 0
    for i in range(len(true_labels)):
        if predicted_labels[i] == true_labels[i]:
            correct = correct + 1

    accuracy = correct / len(true_labels)

    return {
        'accuracy': accuracy,
    }

# ---------- PART 9: Training configuration ----------
print("\n" + "=" * 50)
print("CONFIGURING TRAINING")
print("=" * 50)

if TEST_MODE:
    number_of_epochs = 1
else:
    number_of_epochs = 3

training_args = TrainingArguments(
    output_dir=OUTPUT_DIR,
    num_train_epochs=number_of_epochs,
    per_device_train_batch_size=16,
    per_device_eval_batch_size=32,
    eval_strategy="epoch",
    save_strategy="epoch",
    learning_rate=2e-5,
    weight_decay=0.01,
    logging_steps=50,
    load_best_model_at_end=True,
    metric_for_best_model='accuracy',
    report_to='none',
)

print(f"Epochs: {number_of_epochs}")
print(f"Batch size: 16")
print(f"Learning rate: 0.00002")

# ---------- PART 10: Train ----------
print("\n" + "=" * 50)
print("STARTING TRAINING")
print("=" * 50)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_dataset,
    eval_dataset=val_dataset,
    compute_metrics=compute_metrics,
)

trainer.train()

# ---------- PART 11: Final evaluation ----------
print("\n" + "=" * 50)
print("FINAL EVALUATION")
print("=" * 50)

results = trainer.evaluate()
accuracy = results['eval_accuracy']
accuracy_percent = accuracy * 100
print(f"Accuracy: {accuracy_percent:.2f}%")

# ---------- PART 12: Save model ----------
print("\n" + "=" * 50)
print("SAVING MODEL")
print("=" * 50)

if not os.path.exists(SAVED_MODEL_DIR):
    os.makedirs(SAVED_MODEL_DIR)

model.save_pretrained(SAVED_MODEL_DIR)
tokenizer.save_pretrained(SAVED_MODEL_DIR)

print(f"Model saved to: {SAVED_MODEL_DIR}")

# ---------- PART 13: Quick prediction test ----------
print("\n" + "=" * 50)
print("QUICK PREDICTION TEST")
print("=" * 50)

def predict(text):
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=MAX_LENGTH,
    )

    with torch.no_grad():
        outputs = model(**inputs)

    probabilities = torch.nn.functional.softmax(outputs.logits, dim=-1)
    phishing_probability = probabilities[0][1].item()
    risk_score = int(phishing_probability * 100)

    return risk_score

test_phishing = "Congratulations! You won $1000. Click here to claim now!"
test_legit = "Hi, this is a reminder about our meeting tomorrow at 3pm."

phishing_score = predict(test_phishing)
legit_score = predict(test_legit)

print(f"Phishing test: {phishing_score}/100")
print(f"Legit test:    {legit_score}/100")

if phishing_score > legit_score:
    print("Model is working correctly (phishing scored higher)")
else:
    print("Warning: model scored phishing lower than legitimate")

print("\n" + "=" * 50)
print("TRAINING COMPLETE")
print("=" * 50)