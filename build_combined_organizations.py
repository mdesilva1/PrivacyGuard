
import pandas as pd

healthcare_file = "data/processed/organizations.csv"
company_file = "data/processed/company_candidates_to_review.csv"

output_file = "data/processed/combined_organizations.csv"

print("Loading organization databases...")

healthcare = pd.read_csv(healthcare_file)
companies = pd.read_csv(company_file)

# Keep only approved company candidates
companies = companies[
    companies["decision"] == "INCLUDE"
].copy()

# Standardize healthcare columns
healthcare = healthcare[
    ["name", "name_type", "ror_id", "category"]
].copy()

# Extract company names from ROR fields
def extract_names(value):
    if pd.isna(value):
        return []

    names = []

    for entry in str(value).split(";"):
        entry = entry.strip()

        if not entry:
            continue

        if ":" in entry:
            language, name = entry.split(":", 1)

            if language.strip().lower() not in ["en", "no_lang_code"]:
                continue

            entry = name.strip()

        if entry:
            names.append(entry)

    return names


name_columns = {
    "name": "label",
    "names.types.label": "label",
    "names.types.alias": "alias",
    "names.types.acronym": "acronym",
    "names.types.ror_display": "ror_display"
}

records = []

for _, row in companies.iterrows():
    for column, name_type in name_columns.items():
        for name in extract_names(row[column]):
            records.append({
                "name": name,
                "name_type": name_type,
                "ror_id": row["ror_id"],
                "category": "life_sciences_company"
            })

company_names = pd.DataFrame(records)

# Add verified common-name aliases
verified_aliases = [
    {
        "name": "Amgen",
        "name_type": "alias",
        "ror_id": "https://ror.org/00bc21d89",
        "category": "life_sciences_company"
    }
]

company_names = pd.concat(
    [company_names, pd.DataFrame(verified_aliases)],
    ignore_index=True
)

# Combine both databases
combined = pd.concat(
    [healthcare, company_names],
    ignore_index=True
)

# Remove exact duplicate records
combined = combined.drop_duplicates(
    subset=["name", "name_type", "ror_id"]
)

combined = combined[
    combined["name"].notna() &
    (combined["name"].str.strip() != "")
]

combined.to_csv(output_file, index=False)

print("\nCOMBINED DATABASE CREATED")
print("--------------------------------")
print(f"Healthcare records: {len(healthcare)}")
print(f"Company name records: {len(company_names)}")
print(f"Combined name records: {len(combined)}")
print(f"Unique organizations: {combined['ror_id'].nunique()}")

print("\nCATEGORY BREAKDOWN:")
print(combined.groupby("category")["ror_id"].nunique())

print(f"\nSaved to: {output_file}")
