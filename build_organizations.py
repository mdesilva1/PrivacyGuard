
import pandas as pd
import re

# Path to the downloaded ROR dataset
ror_file = (
    r"C:\Users\Drdes\Downloads\v2.17-2026-12-14-ror-data"
    r"\v2.17-2026-12-14-ror-data.csv"
)

print("Loading ROR dataset...")
df = pd.read_csv(ror_file, low_memory=False)

# Keep active organizations whose types include healthcare
healthcare = df[
    (df["status"] == "active") &
    (df["types"].fillna("").str.contains("healthcare", case=False))
].copy()

print(f"Active healthcare organizations found: {len(healthcare)}")


def extract_names(value):
    """Extract English and untagged names from ROR fields."""

    if pd.isna(value):
        return []

    names = []

    for entry in str(value).split(";"):
        entry = entry.strip()

        if not entry:
            continue

        # Remove language prefixes
        if ":" in entry:
            language, name = entry.split(":", 1)

            if language.strip().lower() not in ["en", "no_lang_code"]:
                continue

            entry = name.strip()

        if entry:
            names.append(entry)

    return names


# Map ROR columns to descriptive name types
name_columns = {
    "names.types.label": "label",
    "names.types.alias": "alias",
    "names.types.acronym": "acronym",
    "names.types.ror_display": "ror_display"
}

records = []

for _, row in healthcare.iterrows():

    for column, name_type in name_columns.items():

        extracted_names = extract_names(row[column])

        for name in extracted_names:

            # Normalize whitespace
            name = re.sub(r"\s+", " ", name).strip()

            if name:
                records.append({
                    "name": name,
                    "name_type": name_type,
                    "ror_id": row["id"],
                    "category": "healthcare"
                })


# Create the database
organizations = pd.DataFrame(records)

# Remove exact duplicate records
organizations = organizations.drop_duplicates(
    subset=["name", "name_type", "ror_id"]
)

# Remove empty names
organizations = organizations[
    organizations["name"].notna() &
    (organizations["name"] != "")
]

# Save the database
output_file = "data/processed/organizations.csv"

organizations.to_csv(output_file, index=False)

print("\nDATABASE CREATED SUCCESSFULLY")
print("--------------------------------")
print(f"Total name records: {len(organizations)}")
print(f"Unique organization IDs: {organizations['ror_id'].nunique()}")
print(f"Unique organization names: {organizations['name'].nunique()}")

print("\nNAME TYPES:")
print(organizations["name_type"].value_counts())

print("\nSAMPLE RECORDS:")
print(organizations.sample(
    min(10, len(organizations)),
    random_state=42
).to_string(index=False))
