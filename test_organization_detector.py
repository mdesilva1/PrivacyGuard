
from organization_detector import OrganizationDetector

detector = OrganizationDetector()

# Each example contains:
# text = sentence to test
# expected = organization names that should be detected

test_cases = [
    # Pharmaceutical companies
    {
        "text": "Olivia Martinez works at Pfizer.",
        "expected": ["Pfizer"]
    },
    {
        "text": "John works at Amgen.",
        "expected": ["Amgen"]
    },
    {
        "text": "Sarah is employed at Sun Pharma.",
        "expected": ["Sun Pharma"]
    },

    # Biotechnology companies
    {
        "text": "Michael works at Vir Biotechnology.",
        "expected": ["Vir Biotechnology"]
    },
    {
        "text": "Emily joined Affimed Therapeutics.",
        "expected": ["Affimed Therapeutics"]
    },

    # Healthcare organizations
    {
        "text": "I received treatment at Tufts Medical Center.",
        "expected": ["Tufts Medical Center"]
    },
    {
        "text": "The patient was referred to John Radcliffe Hospital.",
        "expected": ["John Radcliffe Hospital"]
    },
    {
        "text": "She works at Hoag.",
        "expected": ["Hoag"]
    },
    {
        "text": "I work at Mercy.",
        "expected": ["Mercy"]
    },

    # Negative examples
    {
        "text": "Please show mercy to others.",
        "expected": []
    },
    {
        "text": "I visited BMC yesterday.",
        "expected": []
    },
    {
        "text": "The company develops new software.",
        "expected": []
    },
    {
        "text": "I enjoy visiting hospitals.",
        "expected": []
    },
    {
        "text": "Pharmaceutical companies develop medicines.",
        "expected": []
    }
]

tp = 0
fp = 0
fn = 0
tn = 0

failed_tests = []

for case in test_cases:

    text = case["text"]

    expected = {
        name.casefold()
        for name in case["expected"]
    }

    results = detector.detect(text)

    actual = {
        result["value"].casefold()
        for result in results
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
            "text": text,
            "expected": sorted(expected),
            "actual": sorted(actual)
        })

precision = tp / (tp + fp) if tp + fp else 0
recall = tp / (tp + fn) if tp + fn else 0

f1 = (
    2 * precision * recall / (precision + recall)
    if precision + recall else 0
)

print("\nORGANIZATION DETECTOR EVALUATION")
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
