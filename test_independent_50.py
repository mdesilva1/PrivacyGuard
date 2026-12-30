
from detector import detect_all_pii

test_cases = [

    # PERSONAL INFORMATION (1–8)
    {"text": "Daniel Brooks can be reached at daniel.brooks@example.com.", "expected": ["PERSON", "EMAIL"]},
    {"text": "Sarah Johnson called the office yesterday.", "expected": ["PERSON"]},
    {"text": "The patient's phone number is 415-555-0198.", "expected": ["PHONE"]},
    {"text": "His Social Security number is 123-45-6789.", "expected": ["SSN"]},
    {"text": "Her birth date is 04/15/2002.", "expected": ["DATE"]},
    {"text": "Michael Smith lives in Boston.", "expected": ["PERSON", "GPE"]},
    {"text": "Contact Jessica at jessica@example.org.", "expected": ["PERSON", "EMAIL"]},
    {"text": "David Wilson can be reached at 212-555-0147.", "expected": ["PERSON", "PHONE"]},

    # MEDICAL CONDITIONS (9–15)
    {"text": "The patient was diagnosed with diabetes.", "expected": ["MEDICAL"]},
    {"text": "She has asthma.", "expected": ["MEDICAL"]},
    {"text": "His medical history includes hypertension.", "expected": ["MEDICAL"]},
    {"text": "The patient suffers from arthritis.", "expected": ["MEDICAL"]},
    {"text": "She was diagnosed with depression.", "expected": ["MEDICAL"]},
    {"text": "The patient has kidney disease.", "expected": ["MEDICAL"]},
    {"text": "He was diagnosed with cancer.", "expected": ["MEDICAL"]},

    # MEDICATIONS (16–21)
    {"text": "The patient takes metformin.", "expected": ["MEDICATION"]},
    {"text": "She was prescribed ibuprofen.", "expected": ["MEDICATION"]},
    {"text": "He takes insulin every morning.", "expected": ["MEDICATION"]},
    {"text": "The patient received amoxicillin.", "expected": ["MEDICATION"]},
    {"text": "Her doctor prescribed lisinopril.", "expected": ["MEDICATION"]},
    {"text": "The patient takes atorvastatin.", "expected": ["MEDICATION"]},

    # TREATMENTS AND SYMPTOMS (22–28)
    {"text": "The patient underwent chemotherapy.", "expected": ["TREATMENT"]},
    {"text": "She received radiation therapy.", "expected": ["TREATMENT"]},
    {"text": "The patient underwent surgery.", "expected": ["TREATMENT"]},
    {"text": "He received physical therapy.", "expected": ["TREATMENT"]},
    {"text": "The patient reports headaches.", "expected": ["SYMPTOM"]},
    {"text": "She experiences nausea.", "expected": ["SYMPTOM"]},
    {"text": "The patient reports chest pain.", "expected": ["SYMPTOM"]},

    # ORGANIZATIONS (29–36)
    {"text": "Olivia works at Pfizer.", "expected": ["PERSON", "ORG"]},
    {"text": "John works at Amgen.", "expected": ["PERSON", "ORG"]},
    {"text": "Sarah is employed at Sun Pharma.", "expected": ["PERSON", "ORG"]},
    {"text": "Michael works at Vir Biotechnology.", "expected": ["PERSON", "ORG"]},
    {"text": "She received treatment at Tufts Medical Center.", "expected": ["ORG"]},
    {"text": "The patient was referred to John Radcliffe Hospital.", "expected": ["ORG"]},
    {"text": "Emily works at Hoag.", "expected": ["PERSON", "ORG"]},
    {"text": "I work at Mercy.", "expected": ["ORG"]},

    # MULTIPLE CATEGORIES (37–42)
    {"text": "Olivia Martinez takes metformin and works at Pfizer.", "expected": ["PERSON", "MEDICATION", "ORG"]},
    {"text": "Daniel Brooks was diagnosed with asthma. Contact him at daniel@example.com.", "expected": ["PERSON", "MEDICAL", "EMAIL"]},
    {"text": "Sarah received chemotherapy and called 415-555-0198.", "expected": ["PERSON", "TREATMENT", "PHONE"]},
    {"text": "Michael works at Amgen and lives in California.", "expected": ["PERSON", "ORG", "GPE"]},
    {"text": "The patient reports fatigue and takes ibuprofen.", "expected": ["SYMPTOM", "MEDICATION"]},
    {"text": "Jessica was diagnosed with diabetes and referred to Tufts Medical Center.", "expected": ["PERSON", "MEDICAL", "ORG"]},

    # NEGATIVE EXAMPLES (43–50)
    {"text": "The weather was sunny and warm today.", "expected": []},
    {"text": "The company develops software for businesses.", "expected": []},
    {"text": "I enjoy running in the park.", "expected": []},
    {"text": "Please show mercy to others.", "expected": []},
    {"text": "The movie was entertaining and received good reviews.", "expected": []},
    {"text": "Pharmaceutical companies develop new medicines.", "expected": []},
    {"text": "She enjoys reading books on weekends.", "expected": []},
    {"text": "The students completed their science project.", "expected": []}
]


tp = 0
fp = 0
fn = 0
tn = 0

failed_tests = []

for index, case in enumerate(test_cases, start=1):

    results = detect_all_pii(case["text"])

    expected = set(case["expected"])
    actual = {item["type"] for item in results}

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
            "number": index,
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

print("\nINDEPENDENT EVALUATION - 50 EXAMPLES")
print("--------------------------------------")
print(f"Test examples: {len(test_cases)}")
print(f"True positives: {tp}")
print(f"False positives: {fp}")
print(f"False negatives: {fn}")
print(f"True negatives: {tn}")
print(f"Precision: {precision:.2f}")
print(f"Recall: {recall:.2f}")
print(f"F1-score: {f1:.2f}")

print("\nFAILED TESTS")
print("--------------------------------------")

if not failed_tests:
    print("No failed tests.")
else:
    for test in failed_tests:
        print(f"\nTest #{test['number']}")
        print("TEXT:", test["text"])
        print("EXPECTED:", test["expected"])
        print("ACTUAL:", test["actual"])
