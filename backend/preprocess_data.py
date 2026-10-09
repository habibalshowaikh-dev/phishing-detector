import pandas as pd
import os
from sklearn.model_selection import train_test_split

# ---------- PART 1: File paths ----------
input_path = "../dataset/phishing_dataset.csv"
train_path = "../dataset/train.csv"
val_path = "../dataset/val.csv"

# ---------- PART 2: Load dataset ----------
if not os.path.exists(input_path):
    print(f"ERROR: Dataset not found at {input_path}")
    exit(1)

print(f"Loading {input_path}...")
df = pd.read_csv(input_path, encoding='latin-1', on_bad_lines='skip')
print(f"Loaded {len(df):,} rows")

# ---------- PART 3: Inspect columns ----------
print("\nColumn names:", list(df.columns))

# Find text and label columns (same logic as verify_dataset.py)
if 'body' in df.columns:
    body_col = 'body'
elif 'text' in df.columns:
    body_col = 'text'
elif 'message' in df.columns:
    body_col = 'message'
else:
    print("ERROR: No body/text column found")
    exit(1)

if 'subject' in df.columns:
    subject_col = 'subject'
else:
    subject_col = None
    print("WARNING: No subject column found. Using body only.")

if 'label' in df.columns:
    label_col = 'label'
else:
    print("ERROR: No label column found")
    exit(1)

print(f"\nUsing text column: '{body_col}'")
print(f"Using label column: '{label_col}'")
if subject_col:
    print(f"Using subject column: '{subject_col}'")

# ---------- PART 4: Handle missing values ----------
print("\n" + "=" * 50)
print("HANDLING MISSING VALUES")
print("=" * 50)

before = len(df)
df = df.dropna(subset=[body_col])
after = len(df)
print(f"Dropped {before - after} rows with missing body")

# Also drop rows with empty string body
df = df[df[body_col].astype(str).str.strip() != '']
print(f"After removing empty bodies: {len(df):,} rows")

# ---------- PART 5: Combine subject + body ----------
print("\n" + "=" * 50)
print("COMBINING SUBJECT + BODY")
print("=" * 50)

if subject_col:
    # Handle missing subjects gracefully
    df[subject_col] = df[subject_col].fillna('').astype(str)
    df['text'] = df[subject_col].str.strip() + ' ' + df[body_col].astype(str).str.strip()
else:
    df['text'] = df[body_col].astype(str).str.strip()

# Clean up extra whitespace
df['text'] = df['text'].str.replace(r'\s+', ' ', regex=True)

# ---------- PART 6: Truncate long emails ----------
print("\n" + "=" * 50)
print("TRUNCATING LONG EMAILS")
print("=" * 50)

MAX_CHARS = 2000  # ~500 tokens, safe under BERT's 512-token limit

df['text_length'] = df['text'].str.len()
over_limit = (df['text_length'] > MAX_CHARS).sum()
print(f"Emails over {MAX_CHARS} chars: {over_limit:,}")

df['text'] = df['text'].str[:MAX_CHARS]

print(f"Text length stats after truncation:")
print(f"  Min: {df['text'].str.len().min()}")
print(f"  Mean: {df['text'].str.len().mean():.0f}")
print(f"  Max: {df['text'].str.len().max()}")

# ---------- PART 7: Ensure label is integer ----------
df[label_col] = df[label_col].astype(int)

# ---------- PART 8: Keep only text and label columns ----------
df_final = df[['text', label_col]].copy()
df_final = df_final.rename(columns={label_col: 'label'})

print("\n" + "=" * 50)
print("FINAL DATASET")
print("=" * 50)
print(f"Total rows: {len(df_final):,}")
print(f"Label distribution:")
print(df_final['label'].value_counts())
print(f"Phishing ratio: {(df_final['label'] == 1).mean() * 100:.1f}%")

# ---------- PART 9: Train/Validation split ----------
print("\n" + "=" * 50)
print("SPLITTING TRAIN/VALIDATION")
print("=" * 50)

train_df, val_df = train_test_split(
    df_final,
    test_size=0.2,
    stratify=df_final['label'],
    random_state=42
)

print(f"Training set: {len(train_df):,} rows")
print(f"  Phishing: {(train_df['label'] == 1).sum():,} ({(train_df['label'] == 1).mean() * 100:.1f}%)")
print(f"  Legitimate: {(train_df['label'] == 0).sum():,} ({(train_df['label'] == 0).mean() * 100:.1f}%)")

print(f"\nValidation set: {len(val_df):,} rows")
print(f"  Phishing: {(val_df['label'] == 1).sum():,} ({(val_df['label'] == 1).mean() * 100:.1f}%)")
print(f"  Legitimate: {(val_df['label'] == 0).sum():,} ({(val_df['label'] == 0).mean() * 100:.1f}%)")

# ---------- PART 10: Save to CSV ----------
print("\n" + "=" * 50)
print("SAVING FILES")
print("=" * 50)

train_df.to_csv(train_path, index=False)
val_df.to_csv(val_path, index=False)

print(f"Saved {train_path} ({os.path.getsize(train_path) / 1024 / 1024:.1f} MB)")
print(f"Saved {val_path} ({os.path.getsize(val_path) / 1024 / 1024:.1f} MB)")

print("\n" + "=" * 50)
print("PREPROCESSING COMPLETE")
print("=" * 50)