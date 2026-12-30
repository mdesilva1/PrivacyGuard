
from detector import detect_all_pii

test_cases = [
    # Personal information
    {
        "text": "Daniel Brooks can be reached at daniel.brooks@example.com.",
        "expected": ["EMAIL","PERSON"]
    },
    {
        "text": "The patient's phone number is 415-555-0198.",
        "expected": ["PHONE"]
    },

    # Medical information
    {
        "text": "The patient was diagnosed with asthma.",
        "expected": ["MEDICAL"]
    },
    {
        "text": "She takes ibuprofen every morning.",
        "expected": ["MEDICATION"]
    },
    {
        "text": "He underwent chemotherapy last month.",
        "expected": ["TREATMENT"]
    },

    # Organization information
    {
        "text": "Daniel works at Pfizer.",
        "expected": ["PERSON", "ORG"]
    },
    {
        "text": "She received treatment at Tufts Medical Center.",
        "expected": ["ORG"]
    },

    # Negative examples
    {
        "text": "The weather was sunny and warm today.",
        "expected": []
    },
    {
        "text": "The company develops software for businesses.",
        "expected": []
    },
    {
        "text": "I enjoy running in the park.",
        "expected": []
    }
]

tp = 0
fp = 0
fn = 0
tn = 0

failed_tests = []

for case in test_cases:

    results = detect_all_pii(case["text"])

    expected = set(case["expected"])

    actual = {
        item["type"]
        for item in results
    }

    correct = expected & actual
    unexpected = actual - expected
    missed = expected - actual

    tp += len(correct)
    fp += len(unexpected)
    fn += len(missed)

    if not expected and not actual:
        tn += 1

    if unexpected or missed:
        failed_tests.append({
            "text": case["text"],
            "expected": sorted(expected),
            "actual": sorted(actual)
        })

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0

f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)

print("\nINDEPENDENT EVALUATION RESULTS")
print("--------------------------------")
print(f"Test examples: {len(test_cases)}")
print(f"True positives: {tp}")
print(f"False positives: {fp}")
print(f"False negatives: {fn}")
print(f"True negatives: {tn}")
print(f"Precision: {precision:.2f}")
print(f"Recall: {recall:.2f}")
print(f"F1-score: {f1:.2f}")

print("\nFAILED TESTS:")

if not failed_tests:
    print("No failed tests.")
else:
    for test in failed_tests:
        print("\nTEXT:", test["text"])
        print("EXPECTED:", test["expected"])
        print("ACTUAL:", test["actual"])
