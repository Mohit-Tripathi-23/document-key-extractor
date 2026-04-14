# Document Key Extractor Dashboard

A Streamlit-based application to upload PDF or image documents and extract important key fields from them.

## Features

- Upload PDF, JPG, JPEG, PNG
- Extract raw text from document
- Detect common fields:
  - Name
  - DOB
  - PAN
  - Aadhaar
  - Account Number
  - IFSC
  - Loan Amount
  - Address
  - Mobile Number
  - Email
- Custom key search
- Download results as CSV

## Installation

```bash
git clone  https://github.com/Mohit-Tripathi-23/document-key-extractor.git
cd document-key-extractor-streamlit
pip install -r requirements.txt
streamlit run app.py