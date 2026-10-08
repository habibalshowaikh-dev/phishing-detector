# AI-Powered Phishing Email Detector 
 
A Chrome extension integrated with Gmail that uses a fine-tuned BERT model to detect phishing emails. 
 
## Project Structure 
- backend/ - Flask API and BERT model 
- chrome_extension/ - Chrome extension files 
- dataset/ - Phishing email dataset 
- models/ - Fine-tuned model files 
- docs/ - Documentation and diagrams 
 
## Author 
Habib Taher Habib Taher Yusuf Alshowaikh 
 
## Supervisor 
Dr. Omar Abahussain 

## Dataset

The project uses a phishing email dataset from Kaggle:

### Statistics
- **Total emails**: 39,154
- **Legitimate (label=0)**: 17,312 (44.2%)
- **Phishing (label=1)**: 21,842 (55.8%)
- **Columns**: sender, receiver, date, subject, body, label, urls
- **Text column**: `body`
- **Label column**: `label` (0 = legitimate, 1 = phishing)

### Setup
1. Download the dataset from Kaggle
2. Save the CSV as `dataset/phishing_dataset.csv`
3. Run `backend/verify_dataset.py` to confirm the format

### Why the CSV Is Not in This Repo
The dataset is excluded from Git (see `.gitignore`) because:
- It's 10+ MB — datasets belong in dedicated storage, not code repos
- Git is designed for text files that change line-by-line, not binary data
- Anyone cloning this repo should download the dataset separately

### Verification
The dataset was verified using `backend/verify_dataset.py`, which checks:
- File existence and path
- Row count and column names
- Text column and label column detection
- Class balance (phishing vs. legitimate ratio)