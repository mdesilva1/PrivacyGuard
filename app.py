
import streamlit as st
import pandas as pd
from detector import detect_all_pii, redact_pii

# Page configuration
st.set_page_config(
    page_title="PrivacyGuard",
    page_icon="🔒",
    layout="wide"
)

# Dashboard heading
st.title("🔒 PrivacyGuard")
st.caption("Personal Information Detection & Redaction")
st.divider()

st.markdown("""
Identify potentially sensitive information in text using
Natural Language Processing and Regular Expressions.
""")

# Input section
st.subheader("Text Scanner")

user_text = st.text_area(
    "Enter text to scan:",
    height=180,
    placeholder="Example: Sarah Johnson works at Google..."
)

# Scan button
if st.button("🔍 Scan for PII", type="primary"):

    if user_text.strip():

        detected = detect_all_pii(user_text)
        redacted = redact_pii(user_text)

        # Calculate category counts
        summary = {}

        for item in detected:
            category = item["type"]
            summary[category] = summary.get(category, 0) + 1

        # Detection overview
        st.divider()
        st.subheader("Detection Overview")

        col1, col2 = st.columns(2)

        with col1:
            st.metric("Total Entities Detected", len(detected))

        with col2:
            st.metric("PII Categories Found", len(summary))

        # Detection chart
        if summary:
            st.subheader("Detection Breakdown")

            chart_data = pd.DataFrame(
                list(summary.items()),
                columns=["Category", "Count"]
            )

            st.bar_chart(
                chart_data,
                x="Category",
                y="Count"
            )

        # Detailed results
        st.subheader("Detected Information")

        if detected:
            results_df = pd.DataFrame(detected)
            st.dataframe(results_df, use_container_width=True)
        else:
            st.success("No potential PII detected.")

        # Redacted text
        st.subheader("Redacted Text")
        st.code(redacted)

        # Download button
        st.download_button(
            label="Download Redacted Text",
            data=redacted,
            file_name="privacyguard_redacted.txt",
            mime="text/plain"
        )

    else:
        st.warning("Please enter some text before scanning.")
