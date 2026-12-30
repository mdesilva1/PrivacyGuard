
from detector import detect_all_pii

# Synthetic test dataset.
# Each expected result is a (text, category) pair.
data = [
    {
        "text": "Sarah Johnson works at Google. Email: sarah@example.com",
        "expected": [
            ("Sarah Johnson", "PERSON"),
            ("Google", "ORG"),
            ("sarah@example.com", "EMAIL")
        ]
    },
    {
        "text": "Call Michael Brown at 555-123-4567.",
        "expected": [
            ("Michael Brown", "PERSON"),
            ("555-123-4567", "PHONE")
        ]
    },
    {
        "text": "Emily lives in California.",
        "expected": [
            ("Emily", "PERSON"),
            ("California", "GPE")
        ]
    },
    {
        "text": "My SSN is 123-45-6789.",
        "expected": [
            ("123-45-6789", "SSN")
        ]
    },
    {
        "text": "My date of birth is 04/15/2004.",
        "expected": [
            ("04/15/2004", "DATE")
        ]
    },
    {
        "text": "Sarah was diagnosed with cancer.",
        "expected": [
            ("Sarah", "PERSON"),
            ("cancer", "MEDICAL")
        ]
    },
    {
        "text": "The patient has diabetes.",
        "expected": [
            ("diabetes", "MEDICAL")
        ]
    },
    {
        "text": "Michael has asthma and hypertension.",
        "expected": [
            ("Michael", "PERSON"),
            ("asthma", "MEDICAL"),
            ("hypertension", "MEDICAL")
        ]
    },
    {
        "text": "His medical history includes hypertension.",
        "expected": [
            ("hypertension", "MEDICAL")
        ]
    },
    {
        "text": "The patient takes metformin.",
        "expected": [
            ("metformin", "MEDICATION")
        ]
    },
    {
        "text": "She takes insulin every morning.",
        "expected": [
            ("insulin", "MEDICATION")
        ]
    },
    {
        "text": "The patient underwent surgery.",
        "expected": [
            ("surgery", "TREATMENT")
        ]
    },
    {
        "text": "The patient reports headaches.",
        "expected": [
            ("headaches", "SYMPTOM")
        ]
    },
    {
        "text": "The patient experiences nausea.",
        "expected": [
            ("nausea", "SYMPTOM")
        ]
    },
    {
        "text": "I love the song Diabetes Blues.",
        "expected": []
    },
    {
        "text": "The weather is beautiful today.",
        "expected": []
    },
    {
        "text": "Please schedule a meeting for next week.",
        "expected": []
    },
    {
        "text": "The team is preparing a presentation.",
        "expected": []
    }
]

true_positives = 0
false_positives = 0
false_negatives = 0
duplicate_detections = 0

false_positive_examples = []
false_negative_examples = []

for example in data:
    text = example["text"]

    expected = set(example["expected"])

    detected_list = detect_all_pii(text)

    detected = set(
        (item["value"], item["type"])
        for item in detected_list
    )

    # Check for duplicate detections
    duplicate_detections += len(detected_list) - len(detected)

    # Compare expected and detected results
    true_positives += len(expected & detected)
    false_positives += len(detected - expected)
    false_negatives += len(expected - detected)

    if detected - expected:
        false_positive_examples.append({
            "text": text,
            "unexpected": detected - expected
        })

    if expected - detected:
        false_negative_examples.append({
            "text": text,
            "missed": expected - detected
        })

# Calculate evaluation metrics
precision = (
    true_positives / (true_positives + false_positives)
    if true_positives + false_positives > 0 else 0
)

recall = (
    true_positives / (true_positives + false_negatives)
    if true_positives + false_negatives > 0 else 0
)

f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall > 0 else 0
)

# Display results
print("\nPRIVACYGUARD EVALUATION RESULTS")
print("--------------------------------")
print(f"Total test examples: {len(data)}")
print(f"True positives:      {true_positives}")
print(f"False positives:     {false_positives}")
print(f"False negatives:     {false_negatives}")
print(f"Duplicate detections:{duplicate_detections}")

print("\nMETRICS")
print("--------------------------------")
print(f"Precision: {precision:.2f}")
print(f"Recall:    {recall:.2f}")
print(f"F1-score:  {f1:.2f}")

print("\nFALSE POSITIVES")
print("--------------------------------")
if false_positive_examples:
    for example in false_positive_examples:
        print(example)
else:
    print("None")

print("\nFALSE NEGATIVES")
print("--------------------------------")
if false_negative_examples:
    for example in false_negative_examples:
        print(example)
else:
    print("None")
