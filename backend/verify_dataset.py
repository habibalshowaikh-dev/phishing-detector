import pandas as pd
import os

# ---------- PART 1: File path ----------
dataset_path = "../dataset/phishing_dataset.csv"

# ---------- PART 2: Check file exists ----------
if not os.path.exists(dataset_path):
    print(f"ERROR: File not found at {dataset_path}")
    print(f"Current directory: {os.getcwd()}")
    print(f"Files in ../dataset/: {os.listdir('../dataset')}")
    exit(1)
else:
    print(f"File found: {dataset_path}")

# ---------- PART 3: Load the CSV ----------
print(f"\nLoading {dataset_path}...")
df = pd.read_csv(dataset_path, encoding='latin-1', on_bad_lines='skip')

# ---------- PART 4: Show basic info ----------
print("\n" + "=" * 50)
print("DATASET OVERVIEW")
print("=" * 50)
print(f"Total rows: {len(df):,}")
print(f"Total columns: {len(df.columns)}")
print(f"Column names: {list(df.columns)}")

# ---------- PART 5: Detect text column using if/elif/else ----------
text_col = None

if 'text' in df.columns:
    text_col = 'text'
elif 'body' in df.columns:
    text_col = 'body'
elif 'email_body' in df.columns:
    text_col = 'email_body'
elif 'Body' in df.columns:
    text_col = 'Body'
elif 'Email Text' in df.columns:
    text_col = 'Email Text'
elif 'message' in df.columns:
    text_col = 'message'
else:
    text_col = None

# ---------- PART 6: Detect label column using if/elif/else ----------
label_col = None

if 'label' in df.columns:
    label_col = 'label'
elif 'Label' in df.columns:
    label_col = 'Label'
elif 'class' in df.columns:
    label_col = 'class'
elif 'Class' in df.columns:
    label_col = 'Class'
elif 'target' in df.columns:
    label_col = 'target'
else:
    label_col = None

# ---------- PART 7: Report detection results ----------
print("\n" + "=" * 50)
print("COLUMN DETECTION")
print("=" * 50)

if text_col is not None:
    print(f"✓ Text column: '{text_col}'")
else:
    print("✗ No text column found. Available columns:")
    print(list(df.columns))
    exit(1)

if label_col is not None:
    print(f"✓ Label column: '{label_col}'")
else:
    print("✗ No label column found. Available columns:")
    print(list(df.columns))
    exit(1)

# ---------- PART 8: Show label distribution ----------
print("\n" + "=" * 50)
print("LABEL DISTRIBUTION")
print("=" * 50)
print(df[label_col].value_counts())
print(f"\nPhishing ratio: {(df[label_col] == 1).mean() * 100:.1f}%")

# ---------- PART 9: Sample emails ----------
print("\n" + "=" * 50)
print("SAMPLE PHISHING EMAIL (first 400 chars)")
print("=" * 50)
phishing_samples = df[df[label_col] == 1]
if len(phishing_samples) > 0:
    print(phishing_samples[text_col].iloc[0][:400])
else:
    print("No phishing samples found.")

print("\n" + "=" * 50)
print("SAMPLE LEGITIMATE EMAIL (first 400 chars)")
print("=" * 50)
legit_samples = df[df[label_col] == 0]
if len(legit_samples) > 0:
    print(legit_samples[text_col].iloc[0][:400])
else:
    print("No legitimate samples found.")

# ---------- PART 10: Done ----------
print("\n" + "=" * 50)
print("VERIFICATION COMPLETE")
print("=" * 50)