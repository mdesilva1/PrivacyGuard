
import pandas as pd
import re
from pathlib import Path


class OrganizationDetector:

    def __init__(self, database_path="data/processed/combined_organizations.csv"):

        # Load the organization database
        database_path = Path(database_path)

        if not database_path.exists():
            raise FileNotFoundError(
                f"Organization database not found: {database_path}"
            )

        self.organizations = pd.read_csv(database_path)

        # Initially exclude acronyms.
        # We'll evaluate longer acronyms separately later.
        usable = self.organizations[
            self.organizations["name_type"].isin(
                ["label", "alias", "ror_display"]
            )
        ].copy()

        # Create a case-insensitive lookup.
        # One name may correspond to multiple ROR organizations.
    
        # Create a case-insensitive lookup.
        # One name may correspond to multiple ROR organizations.
        self.name_lookup = {}

        # Geographic suffixes that can be removed to create
        # shorter, searchable organization-name variants.
        countries = [
            "United States", "United Kingdom", "South Korea",
            "Hong Kong", "Switzerland", "Netherlands",
            "Portugal", "Germany", "Sweden", "Belgium",
            "France", "Italy", "Spain", "Australia",
            "Austria", "China", "Canada", "India",
            "Japan", "Ireland"
        ]

        for _, row in usable.iterrows():

            name = str(row["name"]).strip()

            if not name:
                continue

            record = {
                "name": name,
                "ror_id": row["ror_id"],
                "category": row["category"]
            }

            # Always retain the original organization name.
            variants = {name}

            # Remove a recognized country suffix, if present.
            for country in countries:
                pattern = r"\s+\(" + re.escape(country) + r"\)$"

                shorter_name = re.sub(
                    pattern,
                    "",
                    name,
                    flags=re.IGNORECASE
                ).strip()

                if shorter_name != name:
                    variants.add(shorter_name)

            # Add original and shortened names to the lookup.
            for variant in variants:

                normalized_name = variant.casefold()

                if normalized_name not in self.name_lookup:
                    self.name_lookup[normalized_name] = []

                if record not in self.name_lookup[normalized_name]:
                    self.name_lookup[normalized_name].append(record)


        # Sort longer names first to prioritize full organization names.
        names = sorted(
            self.name_lookup.keys(),
            key=len,
            reverse=True
        )

        # Build one efficient matching pattern.
        pattern = "|".join(
            re.escape(name) for name in names
        )

        self.pattern = re.compile(
            r"(?<!\w)(?:" + pattern + r")(?!\w)",
            re.IGNORECASE
        )

        print("Organization detector initialized.")
        print(f"Unique searchable names: {len(names)}")


    def has_organization_context(self, text, start, end):

        # Get the sentence containing the matched name
        sentence_start = max(
            text.rfind(".", 0, start),
            text.rfind("!", 0, start),
            text.rfind("?", 0, start)
        ) + 1

        sentence_end = len(text)

        for punctuation in [".", "!", "?"]:
            position = text.find(punctuation, end)

            if position != -1:
                sentence_end = min(sentence_end, position)

        sentence = text[sentence_start:sentence_end].lower()

        context_patterns = [
            r"\bworks?\s+at\b",
            r"\bemployed\s+at\b",
            r"\bbased\s+at\b",
            r"\blocated\s+at\b",
            r"\bvisited\b",
            r"\badmitted\s+to\b",
            r"\breferred\s+to\b",
            r"\btreatment\s+at\b",
            r"\bpatient\s+at\b",
            r"\bappointment\s+at\b",
            r"\bintern(?:ship)?\s+at\b",
            r"\bstaff\s+at\b",
            r"\bpartnered\s+with\b",
            r"\bcontracted\s+with\b",
            r"\bmanufactured\s+by\b",
            r"\bdeveloped\s+by\b",
            r"\bsubsidiary\s+of\b",
            r"\bemployees?\s+of\b"
        ]

        return any(
            re.search(pattern, sentence)
            for pattern in context_patterns
        )

    def detect(self, text):

        detected = []
        seen = set()

        for match in self.pattern.finditer(text):

            matched_name = match.group().casefold()
            span = (match.start(), match.end())

            if span in seen:
                continue

            records = self.name_lookup[matched_name]

            # Short names need additional contextual evidence.
            if len(matched_name) <= 5:

                if not self.has_organization_context(
                    text,
                    match.start(),
                    match.end()
                ):
                    continue

            seen.add(span)

            detected.append({
                "type": "ORG",
                "value": match.group(),
                "start": match.start(),
                "end": match.end(),
                "organizations": records
            })

        return detected


if __name__ == "__main__":

    detector = OrganizationDetector()

    examples = [
        # Pharmaceutical companies
        "Olivia Martinez works at Pfizer.",
        "John works at Amgen.",
        "Sarah is employed at Sun Pharma.",

        # Biotechnology companies
        "Michael works at Vir Biotechnology.",
        "Emily joined Affimed Therapeutics.",

        # Healthcare organizations
        "I received treatment at Tufts Medical Center.",
        "The patient was referred to John Radcliffe Hospital.",
        "She works at Hoag.",

        # Ambiguous short names
        "I visited BMC yesterday.",
        "Please show mercy to others.",
        "The company develops new software.",
        "I work at Mercy.",

        # General text
        "I enjoy visiting hospitals.",
        "Pharmaceutical companies develop medicines."
    ]

    for example in examples:

        results = detector.detect(example)

        print("\nTEXT:", example)
        print("DETECTIONS:", results)