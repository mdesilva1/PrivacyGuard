
import pandas as pd

# File locations
ror_file = (
    r"C:\Users\Drdes\Downloads\v2.17-2026-12-14-ror-data"
    r"\v2.17-2026-12-14-ror-data.csv"
)

candidate_file = "data/processed/company_candidates_openalex.csv"

output_file = "data/processed/company_candidates_review.csv"

print("Loading datasets...")

ror = pd.read_csv(ror_file, low_memory=False)
candidates = pd.read_csv(candidate_file)

# Keep only the ROR fields needed for validation
ror_columns = [
    "id",
    "status",
    "types",
    "names.types.label",
    "names.types.alias",
    "names.types.acronym",
    "names.types.ror_display"
]

ror_subset = ror[ror_columns].copy()

# Match OpenAlex candidates to their ROR records
review = candidates.merge(
    ror_subset,
    left_on="ror_id",
    right_on="id",
    how="left"
)

# Identify records that could not be matched
review["ror_match"] = review["id"].notna()

# Save the review database
review.to_csv(output_file, index=False)

print("\nVALIDATION COMPLETE")
print("--------------------------------")
print(f"OpenAlex candidates: {len(candidates)}")
print(f"Matched to ROR: {review['ror_match'].sum()}")
print(f"Not matched: {(~review['ror_match']).sum()}")

print("\nROR ORGANIZATION TYPES:")
print(review["types"].value_counts().head(20).to_string())

print("\nROR STATUS:")
print(review["status"].value_counts(dropna=False).to_string())

print("\nPFIZER RECORDS:")
pfizer = review[
    review["name"].str.contains("Pfizer", case=False, na=False)
]

print(
    pfizer[
        [
            "name",
            "ror_id",
            "status",
            "types",
            "names.types.label"
        ]
    ].to_string(index=False)
)

print(f"\nSaved review file to: {output_file}")
