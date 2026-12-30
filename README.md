# PrivacyGuard

### An NLP-Based Sensitive Information Detection and Redaction System

PrivacyGuard is a Python-based prototype that uses Natural Language Processing (NLP), regular expressions, and external organization data to identify and redact sensitive information in text.

The project explores how automated information detection can support privacy-conscious data processing, particularly in healthcare-related contexts.

---

## Project Overview

Unstructured text can contain personally identifiable information (PII), medical information, and organizational references. Identifying these details manually can be time-consuming.

PrivacyGuard combines multiple detection techniques to identify potentially sensitive information and replace it with standardized labels.

### Example

**Input:**
```text
Olivia Martinez works at Pfizer.
She takes metformin.
Contact her at olivia@example.com.
```

**Redacted Output:**
```text
[PERSON] works at [ORG].
She takes [MEDICATION].
Contact her at [EMAIL].
```

---

## Features

- **PII Detection:** Identifies names, email addresses, phone numbers, Social Security numbers, dates, and geographic locations.
- **Medical Information Detection:** Identifies medical conditions, medications, treatments, and symptoms using terminology and contextual rules.
- **Organization Detection:** Uses an organization database built from Research Organization Registry (ROR) data and additional company candidates.
- **Automated Redaction:** Replaces detected information with standardized category labels.
- **Interactive Interface:** Provides a Streamlit application for entering text, reviewing detections, and downloading redacted results.
- **Evaluation Framework:** Includes multiple synthetic test suites to examine detection performance and potential false positives and false negatives.

---

## Technical Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| spaCy | Named Entity Recognition |
| Regular Expressions | Pattern-based PII detection |
| Pandas | Organization data processing |
| Scikit-learn | Machine learning utilities |
| Streamlit | Interactive application |
| Jupyter Notebook | Development and experimentation |
| ROR | Organization reference data |
| OpenAlex | Identification of additional company candidates |

---

## Organization Database

PrivacyGuard uses organization records derived from the **Research Organization Registry (ROR)**.

The database combines:

- Healthcare organizations.
- Pharmaceutical and biotechnology company candidates.
- Organization names, aliases, acronyms, and display names.

Additional company candidates were identified using OpenAlex and validated against ROR records.

The resulting database supports organization detection beyond the entities recognized by spaCy alone.

---

## Evaluation

PrivacyGuard was evaluated using several synthetic test suites:

- Original evaluation set.
- Generalization test set.
- Stress test set.
- 50-example independent-style evaluation set.

The latest 50-example evaluation completed without failed tests after debugging and refinement.

**Evaluation limitations:** These evaluations use synthetic examples and are relatively small. They do not establish real-world detection accuracy or guarantee that all sensitive information will be identified.

Future evaluation work should include larger, independently annotated datasets and entity-level precision, recall, and F1-score measurements.

---

## Running the Project

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd PrivacyGuard
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Environment

For Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Download the spaCy English Language Model

```bash
python -m spacy download en_core_web_sm
```

### 6. Launch the Application

```bash
python -m streamlit run app.py
```

---

## Project Structure

```text
PrivacyGuard/
│
├── data/
│   ├── raw/                         # Original ROR dataset
│   └── processed/
│       ├── combined_organizations.csv
│       ├── organizations.csv
│       ├── company_candidates_openalex.csv
│       ├── company_candidates_review.csv
│       └── company_candidates_to_review.csv
│
├── app.py                           # Streamlit application
├── detector.py                      # Main sensitive information detector
├── organization_detector.py         # Organization detection system
│
├── build_organizations.py           # Builds healthcare organization database
├── build_combined_organizations.py  # Combines organization datasets
├── find_company_candidates.py       # Finds company candidates
├── validate_company_candidates.py   # Validates company candidates
├── prepare_company_review.py        # Prepares company records for review
│
├── evaluate.py                  # Original evaluation
├── test_generalization.py       # Generalization testing
├── test_independent.py          # Independent synthetic tests
├── test_independent_50.py       # 50-example evaluation
├── test_organization_detector.py # Organization detection tests
├── test_stress.py               # Stress testing
├── test_full_redaction.py       # Full redaction testing
│
├── PrivacyGuard.ipynb               # Development notebook
├── requirements.txt
└── README.md
```

---

## Limitations and Future Improvements

PrivacyGuard is an experimental prototype, not a production privacy or compliance solution.

**Privacy Note:** PrivacyGuard is a research and educational prototype. Do not use it to process real sensitive, personal, or medical information.

### Current Limitations

- Detection depends on predefined patterns, dictionaries, contextual rules, and NLP model predictions.
- Ambiguous names and geographic references may be incorrectly classified.
- Organization coverage depends on the available reference data.
- Synthetic evaluation examples do not fully represent real-world text.
- Detection errors may result in sensitive information being missed or incorrectly redacted.

### Potential Future Improvements

- Expand and diversify evaluation datasets.
- Introduce entity-level precision, recall, and F1 evaluation.
- Improve contextual disambiguation.
- Expand organization and medical terminology coverage.
- Investigate additional NLP models and detection techniques.

---

## Motivation

This project explores the intersection of Data Science, Natural Language Processing, and healthcare data privacy.

It was developed to gain practical experience building an end-to-end data processing system, integrating external datasets, evaluating model behavior, and designing an interactive application.

---

## Author

**Mila De Silva**

- [GitHub](https://github.com/mdesilva1)
- [LinkedIn](https://www.linkedin.com/in/miladesilva)
- [Email](miladesilva25@gmail.com)