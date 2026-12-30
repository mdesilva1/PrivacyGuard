
import json
import urllib.parse
import urllib.request
import pandas as pd
from pathlib import Path

# Search terms for pharmaceutical and biotechnology organizations
search_terms = [
    "pharmaceutical",
    "biotechnology",
    "biopharmaceutical",
    "pharma",
    "therapeutics",
    "vaccine",
    "genomics",
    "drug discovery",
    "Pfizer"
]

all_results = []

print("Searching OpenAlex for company candidates...\n")

for term in search_terms:

    print(f"Searching: {term}")

    params = {
        "search": term,
        "filter": "type:company",
        "per-page": 50,
        "page": 1,
        "select": (
            "id,ror,display_name,display_name_alternatives,"
            "display_name_acronyms,type,works_count,country_code"
        )
    }

    url = (
        "https://api.openalex.org/institutions?"
        + urllib.parse.urlencode(params)
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "PrivacyGuard-OrganizationResearch/1.0"}
    )

    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            data = json.loads(response.read().decode("utf-8"))

        results = data.get("results", [])

        for item in results:

            # Only keep organizations linked to a ROR record
            if not item.get("ror"):
                continue

            all_results.append({
                "openalex_id": item.get("id"),
                "ror_id": item.get("ror"),
                "name": item.get("display_name"),
                "alternatives": " | ".join(
                    item.get("display_name_alternatives") or []
                ),
                "acronyms": " | ".join(
                    item.get("display_name_acronyms") or []
                ),
                "type": item.get("type"),
                "works_count": item.get("works_count"),
                "country_code": item.get("country_code"),
                "matched_search": term
            })

        print(f"  Candidates returned: {len(results)}")

    except Exception as error:
        print(f"  Search failed: {error}")


# Create a candidate database
candidates = pd.DataFrame(all_results)

if candidates.empty:
    print("\nNo candidates found. Check your internet connection.")
else:

    # Combine results for organizations found by multiple searches
    candidates = (
        candidates.groupby("ror_id", as_index=False)
        .agg({
            "openalex_id": "first",
            "name": "first",
            "alternatives": "first",
            "acronyms": "first",
            "type": "first",
            "works_count": "max",
            "country_code": "first",
            "matched_search": lambda values: " | ".join(
                sorted(set(values))
            )
        })
    )

    output_file = Path(
        "data/processed/company_candidates_openalex.csv"
    )

    candidates.to_csv(output_file, index=False)

    print("\nCANDIDATE DATABASE CREATED")
    print("--------------------------------")
    print(f"Unique candidates: {len(candidates)}")
    print(f"Saved to: {output_file}")

    print("\nSAMPLE CANDIDATES:")
    print(
        candidates[
            ["name", "ror_id", "matched_search"]
        ].head(30).to_string(index=False)
    )

    print("\nPFIZER SEARCH RESULTS:")
    print(
        candidates[
            candidates["matched_search"].str.contains(
                "Pfizer", case=False, na=False
            )
        ][["name", "ror_id", "matched_search"]].to_string(index=False)
    )
