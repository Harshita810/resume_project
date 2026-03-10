# ============================================================
# resume_parser.py
# Responsible for extracting text from uploaded PDF resumes
# ============================================================

import PyPDF2
from pdfminer.high_level import extract_text as pdfminer_extract
import io
import re


def extract_text_from_pdf(file_path):
    """
    Extract raw text from a PDF file.
    Tries PyPDF2 first, falls back to pdfminer for better accuracy.

    Args:
        file_path (str): Path to the uploaded PDF file

    Returns:
        str: Extracted text from the PDF
    """
    text = ""

    # --- Method 1: Try PyPDF2 ---
    try:
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        print(f"[PyPDF2 failed] {e}")

    # --- Method 2: Fallback to pdfminer if PyPDF2 gives empty result ---
    if len(text.strip()) < 50:
        try:
            text = pdfminer_extract(file_path)
        except Exception as e:
            print(f"[pdfminer failed] {e}")

    # Clean up the extracted text
    text = clean_text(text)
    return text


def clean_text(text):
    """
    Clean extracted text by removing extra whitespace and special characters.

    Args:
        text (str): Raw extracted text

    Returns:
        str: Cleaned text
    """
    if not text:
        return ""

    # Replace multiple newlines with single space
    text = re.sub(r'\n+', ' ', text)

    # Replace multiple spaces with single space
    text = re.sub(r'\s+', ' ', text)

    # Remove non-ASCII characters (optional)
    text = text.encode('ascii', errors='ignore').decode()

    return text.strip()


def extract_text_from_bytes(file_bytes):
    """
    Extract text from PDF bytes (for in-memory file handling in Flask).

    Args:
        file_bytes: File content as bytes

    Returns:
        str: Extracted text
    """
    text = ""
    try:
        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        print(f"[extract_from_bytes error] {e}")

    text = clean_text(text)
    return text
