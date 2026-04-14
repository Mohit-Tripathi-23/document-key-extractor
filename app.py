import streamlit as st
import pandas as pd
from extractor import (
    extract_text_from_file,
    extract_key_values,
    default_key_patterns,
    extract_single_text_key
)

st.set_page_config(page_title="Document Key Extractor", layout="wide")

st.title("Document Key Extractor Dashboard")
st.write(
    "Upload a PDF or image document and extract important fields such as "
    "Name, DOB, PAN, Aadhaar, Account Number, IFSC, and more."
)

uploaded_file = st.file_uploader(
    "Upload a PDF, JPG, JPEG, or PNG file",
    type=["pdf", "jpg", "jpeg", "png"]
)

mode = st.radio(
    "Extraction Mode",
    ["Standard Key Extraction", "Single Key Extraction"],
    horizontal=True
)

single_key_name = "question"

if mode == "Single Key Extraction":
    single_key_name = st.selectbox(
        "Store full extracted text under",
        ["question", "problem_statement"]
    )

st.subheader("Keys to extract")

default_keys = "\n".join(default_key_patterns().keys())

custom_keys = st.text_area(
    "Enter custom keys, one per line",
    value=default_keys,
    height=220,
    disabled=(mode == "Single Key Extraction")
)

if uploaded_file is not None:
    with st.spinner("Extracting text from document..."):
        extracted_text = extract_text_from_file(uploaded_file)

    st.subheader("Extracted Text")
    st.text_area("Raw Text", extracted_text, height=300)

    if mode == "Single Key Extraction":
        result = extract_single_text_key(extracted_text, single_key_name)
        df = pd.DataFrame([result])

        st.subheader("Extracted Output")
        st.dataframe(df, use_container_width=True)

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Results CSV",
            data=csv,
            file_name=f"{single_key_name}_extraction.csv",
            mime="text/csv"
        )

    else:
        user_keys = [k.strip() for k in custom_keys.splitlines() if k.strip()]
        results = extract_key_values(extracted_text, user_keys)

        st.subheader("Extracted Key-Value Pairs")

        df = pd.DataFrame(results)
        if not df.empty:
            st.dataframe(df, use_container_width=True)

            csv = df.to_csv(index=False).encode("utf-8")
            st.download_button(
                "Download Results CSV",
                data=csv,
                file_name="extracted_document_fields.csv",
                mime="text/csv"
            )
        else:
            st.warning("No matching fields were found.")

        missing_keys = [
            row["key"] for row in results
            if row["value"] in ("Not Found", "", None)
        ]
        if missing_keys:
            st.subheader("Missing Keys")
            st.write(", ".join(missing_keys))