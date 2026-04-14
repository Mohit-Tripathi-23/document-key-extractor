import io
import re
from typing import Dict, List
from PIL import Image
import fitz  # PyMuPDF
import pytesseract

def default_key_patterns() -> Dict[str, str]:
    return {
        "Name": r"(?:Name|Customer Name|Applicant Name)\s*[:\-]?\s*([A-Z][A-Za-z\s]{2,})",
        "DOB": r"(?:DOB|Date of Birth)\s*[:\-]?\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})",
        "PAN": r"\b([A-Z]{5}[0-9]{4}[A-Z])\b",
        "Aadhaar": r"\b(\d{4}\s?\d{4}\s?\d{4})\b",
        "Account Number": r"(?:Account Number|A\/C No\.?|Acc No\.?)\s*[:\-]?\s*([0-9]{8,20})",
        "IFSC": r"\b([A-Z]{4}0[A-Z0-9]{6})\b",
        "Loan Amount": r"(?:Loan Amount|Sanctioned Amount|Amount)\s*[:\-]?\s*₹?\s*([0-9,]+(?:\.\d{1,2})?)",
        "Address": r"(?:Address|Residential Address)\s*[:\-]?\s*([A-Za-z0-9,\-\/\s]{10,})",
        "Mobile Number": r"\b([6-9][0-9]{9})\b",
        "Email": r"\b([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})\b",
        "Document Number": r"(?:Document Number|Doc No\.?|Reference No\.?)\s*[:\-]?\s*([A-Za-z0-9\-\/]+)"
    }

def clean_extracted_text(text: str) -> str:
    text = text.replace("\x00", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{2,}", "\n", text)
    return text.strip()

def extract_text_from_pdf(file_bytes: bytes) -> str:
    text_parts = []
    pdf = fitz.open(stream=file_bytes, filetype="pdf")

    for page in pdf:
        page_text = page.get_text("text")
        if page_text and page_text.strip():
            text_parts.append(page_text)

    text = "\n".join(text_parts).strip()

    if not text:
        ocr_text_parts = []
        for page in pdf:
            pix = page.get_pixmap(dpi=200)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            ocr_text_parts.append(pytesseract.image_to_string(img))
        text = "\n".join(ocr_text_parts)

    return clean_extracted_text(text)

def extract_text_from_image(file_bytes: bytes) -> str:
    image = Image.open(io.BytesIO(file_bytes))
    text = pytesseract.image_to_string(image)
    return clean_extracted_text(text)

def extract_text_from_file(uploaded_file) -> str:
    file_bytes = uploaded_file.read()
    file_name = uploaded_file.name.lower()

    if file_name.endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    return extract_text_from_image(file_bytes)

def extract_key_values(text: str, keys: List[str]) -> List[Dict[str, str]]:
    patterns = default_key_patterns()
    results = []

    for key in keys:
        pattern = patterns.get(key)
        value = "Not Found"

        if pattern:
            match = re.search(pattern, text, flags=re.IGNORECASE | re.MULTILINE)
            if match:
                value = match.group(1).strip()
        else:
            generic_pattern = rf"{re.escape(key)}\s*[:\-]?\s*(.+)"
            match = re.search(generic_pattern, text, flags=re.IGNORECASE)
            if match:
                value = match.group(1).strip()

        results.append({
            "key": key,
            "value": value
        })

    return results

def extract_single_text_key(text: str, key_name: str = "question") -> Dict[str, str]:
    cleaned_text = clean_extracted_text(text)
    return {
        "key": key_name,
        "value": cleaned_text if cleaned_text else "Not Found"
    }