
import pandas as pd
import re

input_file = "data/processed/company_candidates_review.csv"
output_file = "data/processed/company_candidates_to_review.csv"

print("Loading company candidates...")

df = pd.read_csv(input_file)

# Keep active company records
active = df[
    (df["status"] == "active") &
    (df["types"].fillna("").str.contains("company", case=False))
].copy()

# Keywords that strongly suggest a pharmaceutical,
# biotechnology, or life-sciences company
industry_keywords = [
    r"\bpharmaceuticals?\b",
    r"\bpharma\b",
    r"\bbiotechnolog(?:y|ies)\b",
    r"\bbiotech\b",
    r"\bbiopharmaceuticals?\b",
    r"\bbiopharma\b",
    r"\btherapeutics?\b",
    r"\bvaccines?\b",
    r"\bgenomics\b",
    r"\bdrug discovery\b",
    r"\bbiologics?\b",
    r"\bbiosciences?\b",
    r"\blife sciences?\b"
]

# Combine organization names and available aliases
name_columns = [
    "name",
    "names.types.label",
    "names.types.alias",
    "names.types.acronym",
    "names.types.ror_display"
]

def classify_company(row):
    searchable_text = " ".join(
        str(row[column])
        for column in name_columns
        if pd.notna(row[column])
    ).lower()

    for keyword in industry_keywords:
        if re.search(keyword, searchable_text):
            return "INCLUDE"

    return "UNCERTAIN"


# Automatically classify candidates
# Automatically classify candidates
active["decision"] = active.apply(classify_company, axis=1)

# Recognize Pfizer and its regional organizations
pfizer_pattern = r"\bpfizer\b"

pfizer_matches = active["name"].str.contains(
    pfizer_pattern,
    case=False,
    na=False,
    regex=True
)

active.loc[pfizer_matches, "decision"] = "INCLUDE"
active.loc[pfizer_matches, "review_notes"] = (
    "Recognized pharmaceutical company: Pfizer"
)

# Explain why each organization received its classification
active["review_notes"] = active["decision"].apply(
    lambda decision:
        "Matched an industry-related keyword"
        if decision == "INCLUDE"
        else "No strong industry keyword found; manual review recommended"
)

# Select useful columns
review = active[
    [
        "name",
        "ror_id",
        "matched_search",
        "types",
        "names.types.label",
        "names.types.alias",
        "names.types.acronym",
        "names.types.ror_display",
        "decision",
        "review_notes"
    ]
].copy()

review = review.sort_values("decision")

review.to_csv(output_file, index=False)

# Display results
print("\nAUTOMATIC REVIEW COMPLETE")
print("--------------------------------")
print(f"Total active companies: {len(review)}")
print("\nCLASSIFICATION RESULTS:")
print(review["decision"].value_counts())

print(f"\nSaved to: {output_file}")
