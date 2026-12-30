
from detector import detect_all_pii

# Challenging synthetic examples for PrivacyGuard.
# Record the results before changing detector.py.

data = [
    # Multiple identifiers
    {
        "text": "Maria Garcia, email maria@example.org, lives in Nevada.",
        "expected": [
            ("Maria Garcia", "PERSON"),
            ("maria@example.org", "EMAIL"),
            ("Nevada", "GPE")
        ]
    },
    {
        "text": "Call David Lee at 212-555-0199 or email david@example.com.",
        "expected": [
            ("David Lee", "PERSON"),
            ("212-555-0199", "PHONE"),
            ("david@example.com", "EMAIL")
        ]
    },

    # Medical information with varied wording
    {
        "text": "The doctor diagnosed her with arthritis.",
        "expected": [
            ("arthritis", "MEDICAL")
        ]
    },
    {
        "text": "He was prescribed lisinopril.",
        "expected": [
            ("lisinopril", "MEDICATION")
        ]
    },
    {
        "text": "She received chemotherapy last month.",
        "expected": [
            ("chemotherapy", "TREATMENT")
        ]
    },
    {
        "text": "The patient complains of shortness of breath.",
        "expected": [
            ("shortness of breath", "SYMPTOM")
        ]
    },
    {
        "text": "Her symptoms include fever and nausea.",
        "expected": [
            ("fever", "SYMPTOM"),
            ("nausea", "SYMPTOM")
        ]
    },

    # Medical words in unrelated contexts
    {
        "text": "The movie Cancer Diagnosis won an award.",
        "expected": []
    },
    {
        "text": "I read an article about diabetes research.",
        "expected": []
    },
    {
        "text": "The surgery department released its annual report.",
        "expected": []
    },
    {
        "text": "The word insulin appears in this vocabulary exercise.",
        "expected": []
    },

    # Multiple medical categories in one paragraph
    {
        "text": (
            "The patient has diabetes and reports fatigue. "
            "She takes metformin and underwent surgery."
        ),
        "expected": [
            ("diabetes", "MEDICAL"),
            ("fatigue", "SYMPTOM"),
            ("metformin", "MEDICATION"),
            ("surgery", "TREATMENT")
        ]
    },
    {
        "text": (
            "Michael was diagnosed with asthma. "
            "He takes insulin and reports headaches."
        ),
        "expected": [
            ("Michael", "PERSON"),
            ("asthma", "MEDICAL"),
            ("insulin", "MEDICATION"),
            ("headaches", "SYMPTOM")
        ]
    },

    # Dates and identifiers
    {
        "text": "Her date of birth is 1999-08-21.",
        "expected": [
            ("1999-08-21", "DATE")
        ]
    },
    {
        "text": "The patient's SSN is 321-54-9876.",
        "expected": [
            ("321-54-9876", "SSN")
        ]
    },
    {
        "text": "Call the office at 800.555.1234.",
        "expected": [
            ("800.555.1234", "PHONE")
        ]
    },

    # Ordinary text
    {
        "text": "The students completed their statistics homework.",
        "expected": []
    },
    {
        "text": "Please send the meeting notes tomorrow.",
        "expected": []
    },
    {
        "text": "The company opened a new office last week.",
        "expected": []
    },

    # Names and organizations
    {
        "text": "Olivia Martinez works at Pfizer.",
        "expected": [
            ("Olivia Martinez", "PERSON"),
            ("Pfizer", "ORG")
        ]
    },
    {
        "text": "James lives in Oregon.",
        "expected": [
            ("James", "PERSON"),
            ("Oregon", "GPE")
        ]
    },

    # More complex combinations
    {
        "text": (
            "Sarah Johnson was diagnosed with hypertension. "
            "She takes atorvastatin and reports chest pain. "
            "Contact her at sarah@example.com."
        ),
        "expected": [
            ("Sarah Johnson", "PERSON"),
            ("hypertension", "MEDICAL"),
            ("atorvastatin", "MEDICATION"),
            ("chest pain", "SYMPTOM"),
            ("sarah@example.com", "EMAIL")
        ]
    },
    {
        "text": "The patient received radiation therapy and later reported nausea.",
        "expected": [
            ("radiation therapy", "TREATMENT"),
            ("nausea", "SYMPTOM")
        ]
    },
    {
        "text": "She has a history of kidney disease.",
        "expected": [
            ("kidney disease", "MEDICAL")
        ]
    },
    {
        "text": "He underwent physical therapy for several weeks.",
        "expected": [
            ("physical therapy", "TREATMENT")
        ]
    },
    {
        "text": "The patient was diagnosed with heart disease.",
        "expected": [
            ("heart disease", "MEDICAL")
        ]
    },
    {
        "text": "The patient reports a headache and fever.",
        "expected": [
            ("headache", "SYMPTOM"),
            ("fever", "SYMPTOM")
        ]
    },
    {
        "text": "The word cancer appears in a biology textbook.",
        "expected": []
    },
    {
        "text": "My favorite song is called Fever.",
        "expected": []
    },
    {
        "text": "The patient was administered amoxicillin.",
        "expected": [
            ("amoxicillin", "MEDICATION")
        ]
    },
    {
        "text": "David Brown lives in Washington and takes ibuprofen.",
        "expected": [
            ("David Brown", "PERSON"),
            ("Washington", "GPE"),
            ("ibuprofen", "MEDICATION")
        ]
    },
]

true_positives = 0
false_positives = 0
false_negatives = 0
duplicate_detections = 0

for example in data:
    expected = set(example["expected"])

    detected_list = detect_all_pii(example["text"])

    detected = set(
        (item["value"], item["type"])
        for item in detected_list
    )

    duplicate_detections += len(detected_list) - len(detected)

    true_positives += len(expected & detected)
    false_positives += len(detected - expected)
    false_negatives += len(expected - detected)

    if detected - expected:
        print("\nFALSE POSITIVE:")
        print(example["text"])
        print("Unexpected:", detected - expected)

    if expected - detected:
        print("\nFALSE NEGATIVE:")
        print(example["text"])
        print("Missed:", expected - detected)

precision = (
    true_positives / (true_positives + false_positives)
    if true_positives + false_positives else 0
)

recall = (
    true_positives / (true_positives + false_negatives)
    if true_positives + false_negatives else 0
)

f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)

print("\nPRIVACYGUARD STRESS TEST RESULTS")
print("--------------------------------")
print("Test examples:", len(data))
print("True positives:", true_positives)
print("False positives:", false_positives)
print("False negatives:", false_negatives)
print("Duplicate detections:", duplicate_detections)
print(f"Precision: {precision:.2f}")
print(f"Recall:    {recall:.2f}")
print(f"F1-score:  {f1:.2f}")
