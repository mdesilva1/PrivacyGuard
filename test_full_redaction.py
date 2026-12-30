from detector import detect_all_pii, redact_pii

sample_text = """
Olivia Martinez works at Pfizer.
She received treatment at Tufts Medical Center.
She takes metformin.
Contact her at olivia@example.com.
"""

print("ORIGINAL TEXT")
print("----------------")
print(sample_text)

print("\nDETECTED INFORMATION")
print("----------------")
for item in detect_all_pii(sample_text):
    print(item)

print("\nREDACTED TEXT")
print("----------------")
print(redact_pii(sample_text))