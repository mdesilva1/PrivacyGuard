
from detector import detect_all_pii

# New synthetic examples for testing generalization.
# These examples should not be used to modify the detector
# until the initial results have been recorded.

data = [
    {
        "text": "Maria Garcia can be reached at maria.garcia@example.org.",
        "expected": [
            ("Maria Garcia", "PERSON"),
            ("maria.garcia@example.org", "EMAIL")
        ]
    },
    {
        "text": "Contact Robert Wilson at 415-555-0198.",
        "expected": [
            ("Robert Wilson", "PERSON"),
            ("415-555-0198", "PHONE")
        ]
    },
    {
        "text": "The patient's diagnosis was arthritis.",
        "expected": [
            ("arthritis", "MEDICAL")
        ]
    },
    {
        "text": "She was prescribed amoxicillin.",
        "expected": [
            ("amoxicillin", "MEDICATION")
        ]
    },
    {
        "text": "The patient reports chest pain.",
        "expected": [
            ("chest pain", "SYMPTOM")
        ]
    },
    {
        "text": "He received radiation therapy.",
        "expected": [
            ("radiation therapy", "TREATMENT")
        ]
    },
    {
        "text": "The song Cancer Season is popular.",
        "expected": []
    },
    {
        "text": "I take the bus to work every morning.",
        "expected": []
    },
    {
        "text": "The patient has kidney disease and takes insulin.",
        "expected": [
            ("kidney disease", "MEDICAL"),
            ("insulin", "MEDICATION")
        ]
    },
    {
        "text": "Jessica lives in Texas and works at Amazon.",
        "expected": [
            ("Jessica", "PERSON"),
            ("Texas", "GPE"),
            ("Amazon", "ORG")
        ]
    },
    {
        "text": "My SSN is 987-65-4321 and my birthday is 2004-06-18.",
        "expected": [
            ("987-65-4321", "SSN"),
            ("2004-06-18", "DATE")
        ]
    },
    {
        "text": "The patient experienced severe fatigue.",
        "expected": [
            ("fatigue", "SYMPTOM")
        ]
    },
    {
        "text": "Daniel Brown underwent a transplant.",
        "expected": [
            ("Daniel Brown", "PERSON"),
            ("transplant", "TREATMENT")
        ]
    },
    {
        "text": "Please email the project report tomorrow.",
        "expected": []
    },
    {
        "text": "The patient has a history of depression.",
        "expected": [
            ("depression", "MEDICAL")
        ]
    },
    {
        "text": "Sarah's appointment is scheduled for 12/25/2026.",
        "expected": [
            ("Sarah", "PERSON"),
            ("12/25/2026", "DATE")
        ]
    },
    {
        "text": "The patient takes atorvastatin and reports nausea.",
        "expected": [
            ("atorvastatin", "MEDICATION"),
            ("nausea", "SYMPTOM")
        ]
    },
    {
        "text": "The company announced a new product today.",
        "expected": []
    },
]

true_positives = 0
false_positives = 0
false_negatives = 0

for example in data:
    expected = set(example["expected"])

    detected_list = detect_all_pii(example["text"])
    detected = set(
        (item["value"], item["type"])
        for item in detected_list
    )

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

print("\nGENERALIZATION TEST RESULTS")
print("---------------------------")
print("Test examples:", len(data))
print("True positives:", true_positives)
print("False positives:", false_positives)
print("False negatives:", false_negatives)
print(f"Precision: {precision:.2f}")
print(f"Recall:    {recall:.2f}")
print(f"F1-score:  {f1:.2f}")
