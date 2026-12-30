import re
import spacy

from organization_detector import OrganizationDetector

nlp = spacy.load("en_core_web_sm")
organization_detector = OrganizationDetector()

first_names = ["Olivia","Emily", "Sarah", "Michael", "David", "Jessica"]

medical_terms = [
    "diabetes",
    "asthma",
    "cancer",
    "hypertension",
    "depression",
    "arthritis",
    "heart disease",
    "kidney disease"
]


medication_terms = [
    "metformin",
    "insulin",
    "ibuprofen",
    "amoxicillin",
    "lisinopril",
    "atorvastatin"
]

treatment_terms = [
    "chemotherapy",
    "physical therapy",
    "surgery",
    "radiation therapy",
    "dialysis",
    "transplant"
]

symptom_terms = [
    "headache",
    "headaches",
    "fever",
    "fevers",
    "nausea",
    "chest pain",
    "fatigue",
    "shortness of breath"
]

medical_context = [
    "patient",
    "diagnosed",
    "diagnosis",
    "suffers from",
    "has",
    "takes",
    "prescribed",
    "reports",
    "medical history",
    "treatment",
    "underwent",
    "experiences",
    "symptoms",
    "received",
    "administered",
]




def has_medical_context(text, start, end):
    # Find the sentence containing the medical term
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

    medical_context = [
        "patient",
        "diagnosed with",
        "diagnosis of",
        "suffers from",
        "has",
        "takes",
        "prescribed",
        "reports",
        "medical history",
        "treatment",
        "underwent",
        "experiences",
        "symptoms",
        "received",
        "administered"
    ]

    # Check for standard medical context phrases
    if any(context in sentence for context in medical_context):
        return True

    # Handle variations such as "diagnosed her with arthritis"
    if re.search(r"\bdiagnosed\b.{0,40}\bwith\b", sentence):
        return True

    return False



def detect_pii(text):
    detected = []

    # Detect email addresses
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'

    for email in re.findall(email_pattern, text):
        detected.append({
            "type": "EMAIL",
            "value": email
        })

    # Detect phone numbers
    phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'

    for phone in re.findall(phone_pattern, text):
        detected.append({
            "type": "PHONE",
            "value": phone
        })

    # Detect Social Security numbers
    ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'

    for ssn in re.findall(ssn_pattern, text):
        detected.append({
            "type": "SSN",
            "value": ssn
        })

    # Detect dates of birth
    dob_pattern = (
        r'\b(?:'
        r'\d{2}/\d{2}/\d{4}|'
        r'\d{2}-\d{2}-\d{4}|'
        r'\d{4}-\d{2}-\d{2}'
        r')\b'
    )

    for dob in re.findall(dob_pattern, text):
        detected.append({
            "type": "DATE",
            "value": dob
        })



    return detected


def detect_entities(text):
    doc = nlp(text)
    detected = []

    # Detect organizations using our ROR-based database
    organization_matches = organization_detector.detect(text)

    # Identify text already detected by regex
    pii_spans = []

    for item in detect_pii(text):
        pattern = re.escape(item["value"])

        for match in re.finditer(pattern, text):
            pii_spans.append((match.start(), match.end()))

    person_spans = []

    # Process spaCy entities
    
    
    # Process spaCy entities
    for entity in doc.ents:

        entity_start = entity.start_char
        entity_end = entity.end_char

        # Skip entities overlapping regex detections
        overlaps_pii = any(
            entity_start < pii_end and entity_end > pii_start
            for pii_start, pii_end in pii_spans
        )

        if overlaps_pii:
            continue

        # Check whether this entity overlaps a database organization
        overlaps_organization = any(
            entity_start < match["end"]
            and entity_end > match["start"]
            for match in organization_matches
        )

        if entity.label_ == "PERSON":

            if overlaps_organization:
                continue

            entity_text = entity.text

            # Improve detection of first names
            for name in first_names:
                pattern = r'\b' + re.escape(name) + r'\b'
                match = re.search(
                    pattern,
                    entity_text,
                    re.IGNORECASE
                )

                if match:
                    entity_start += match.start()
                    entity_text = text[entity_start:entity_end]
                    break

            detected.append({
                "type": "PERSON",
                "value": entity_text
            })

            person_spans.append((entity_start, entity_end))

        
        elif entity.label_ in ["GPE", "ORG"]:

            # Check whether this entity matches a known first name
            is_known_first_name = any(
                entity.text.lower() == name.lower()
                for name in first_names
            )

            # Skip incorrect GPE classifications
            if entity.label_ == "GPE" and (
                overlaps_organization or is_known_first_name
            ):
                continue

            # Avoid duplicate database organization detections
            if entity.label_ == "ORG" and overlaps_organization:
                continue

            ignored_labels = {
                "SSN",
                "DOB",
                "EMAIL",
                "PHONE",
                "DATE OF BIRTH",
                "SOCIAL SECURITY"
            }

            ignored_gpe = {
                "FEVER",
                "CANCER",
                "DIABETES",
                "INSULIN"
            }

            if entity.text.upper() not in ignored_labels:

                if not (
                    entity.label_ == "GPE"
                    and entity.text.upper() in ignored_gpe
                ):
                    detected.append({
                        "type": entity.label_,
                        "value": entity.text
                    })

    # Add organizations detected by our database
    for match in organization_matches:
        detected.append({
            "type": "ORG",
            "value": match["value"]
        })

    # Supplement spaCy with our first-name dictionary
    for name in first_names:
        pattern = r'\b' + re.escape(name) + r'\b'

        for match in re.finditer(pattern, text, re.IGNORECASE):
            start, end = match.start(), match.end()

            inside_pii = any(
                pii_start <= start and end <= pii_end
                for pii_start, pii_end in pii_spans
            )

            already_detected = any(
                person_start <= start and end <= person_end
                for person_start, person_end in person_spans
            )

            if not inside_pii and not already_detected:
                detected.append({
                    "type": "PERSON",
                    "value": match.group()
                })

                person_spans.append((start, end))


    # Detect medications
    for term in medical_terms:
        medical_pattern = r'\b' + re.escape(term) + r'\b'

        for match in re.finditer(
            medical_pattern,
            text,
            re.IGNORECASE
    ):
            if has_medical_context(text, match.start(), match.end()):
                detected.append({
                    "type": "MEDICAL",
                    "value": match.group()
            })
                
    for term in medication_terms:
        pattern = r'\b' + re.escape(term) + r'\b'

        for match in re.finditer(pattern, text, re.IGNORECASE):
            if has_medical_context(text, match.start(), match.end()):
                detected.append({
                    "type": "MEDICATION",
                    "value": match.group()
            })


    # Detect treatments
    for term in treatment_terms:
        pattern = r'\b' + re.escape(term) + r'\b'

        for match in re.finditer(pattern, text, re.IGNORECASE):
            if has_medical_context(text, match.start(), match.end()):
                detected.append({
                    "type": "TREATMENT",
                    "value": match.group()
            })


    # Detect symptoms
    for term in symptom_terms:
        pattern = r'\b' + re.escape(term) + r'\b'

        for match in re.finditer(pattern, text, re.IGNORECASE):
            if has_medical_context(text, match.start(), match.end()):
                detected.append({
                    "type": "SYMPTOM",
                    "value": match.group()
            })



    return detected


def detect_all_pii(text):
    regex_results = detect_pii(text)
    nlp_results = detect_entities(text)

    return regex_results + nlp_results

def redact_pii(text):
    detected = detect_all_pii(text)

    detected = sorted(
        detected,
        key=lambda x: len(x["value"]),
        reverse=True
    )

    redacted_text = text

    for item in detected:
        original = item["value"]
        replacement = f"[{item['type']}]"

        redacted_text = re.sub(
            re.escape(original),
            replacement,
            redacted_text
        )

    return redacted_text

