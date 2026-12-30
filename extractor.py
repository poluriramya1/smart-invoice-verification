
import os
import json
import pymupdf
import streamlit as st

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pathlib import Path


# Load local .env file
load_dotenv(Path(__file__).with_name(".env"), override=False)


# Read Gemini API key
API_KEY = os.getenv("GEMINI_API_KEY")

# Read Streamlit Cloud secrets if environment key is unavailable
if not API_KEY:
    try:
        API_KEY = st.secrets.get("GEMINI_API_KEY")
    except Exception:
        API_KEY = None


if not API_KEY:
    raise ValueError(
        "Gemini API key not found. Please configure "
        "GEMINI_API_KEY in your .env file or Streamlit secrets."
    )


# Initialize Gemini client
client = genai.Client(api_key=API_KEY)

MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")


# Expected invoice output structure
INVOICE_SCHEMA = {
    "type": "OBJECT",
    "properties": {
        "vendor_name": {"type": "STRING", "nullable": True},
        "invoice_number": {"type": "STRING", "nullable": True},
        "invoice_date": {"type": "STRING", "nullable": True},
        "due_date": {"type": "STRING", "nullable": True},
        "currency": {"type": "STRING", "nullable": True},
        "line_items": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "description": {"type": "STRING"},
                    "quantity": {"type": "NUMBER", "nullable": True},
                    "unit_price": {"type": "NUMBER", "nullable": True},
                    "amount": {"type": "NUMBER", "nullable": True}
                },
                "required": [
                    "description",
                    "quantity",
                    "unit_price",
                    "amount"
                ]
            }
        },
        "subtotal": {"type": "NUMBER", "nullable": True},
        "tax": {"type": "NUMBER", "nullable": True},
        "total": {"type": "NUMBER", "nullable": True},
        "source_pages": {
            "type": "ARRAY",
            "items": {"type": "INTEGER"}
        },
        "extraction_warnings": {
            "type": "ARRAY",
            "items": {"type": "STRING"}
        }
    },
    "required": [
        "vendor_name",
        "invoice_number",
        "invoice_date",
        "due_date",
        "currency",
        "line_items",
        "subtotal",
        "tax",
        "total",
        "source_pages",
        "extraction_warnings"
    ]
}


def extract_invoice(file_bytes, file_name):
    """
    Extract invoice information from PDF or image files
    using Gemini AI.
    """

    extension = os.path.splitext(file_name)[1].lower()
    image_parts = []

    # Process PDF files
    if extension == ".pdf":
        try:
            pdf_document = pymupdf.open(
                stream=file_bytes,
                filetype="pdf"
            )

            if len(pdf_document) > 8:
                pdf_document.close()
                raise ValueError(
                    "Please upload a PDF with no more than 8 pages."
                )

            for page_number, page in enumerate(
                pdf_document, start=1
            ):
                pixmap = page.get_pixmap(
                    matrix=pymupdf.Matrix(2, 2)
                )

                image_parts.append(
                    types.Part.from_bytes(
                        data=pixmap.tobytes("png"),
                        mime_type="image/png"
                    )
                )

            pdf_document.close()

        except Exception as error:
            raise ValueError(
                f"Could not read the PDF: {error}"
            )

    # Process image files
    elif extension in [".png", ".jpg", ".jpeg", ".webp"]:

        mime_types = {
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".webp": "image/webp"
        }

        image_parts.append(
            types.Part.from_bytes(
                data=file_bytes,
                mime_type=mime_types[extension]
            )
        )

    else:
        raise ValueError(
            "Unsupported file. Please upload a PDF, PNG, JPG or WEBP."
        )

    if not image_parts:
        raise ValueError(
            "No readable pages found in the uploaded file."
        )

    prompt = """
    You are an invoice data extraction assistant.

    Carefully examine the supplied invoice pages.

    Extract the vendor, invoice number, dates, currency,
    line items, subtotal, tax and final total.

    Important rules:
    1. Do not invent missing information.
    2. Use null when a value is missing or unreadable.
    3. Preserve the invoice's original currency.
    4. Extract every visible line item.
    5. Do not calculate or guess missing amounts.
    6. Include page numbers where invoice information appears.
    7. Add a warning when text is unclear, incomplete or ambiguous.
    8. Return only information supported by the document.
    """

    # Send document to Gemini
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=[prompt] + image_parts,
        config={
            "response_mime_type": "application/json",
            "response_schema": INVOICE_SCHEMA
        }
    )

    if not response.text:
        raise ValueError(
            "Gemini returned an empty response."
        )

    try:
        extracted_data = json.loads(response.text)

    except json.JSONDecodeError:
        raise ValueError(
            "Gemini returned invalid JSON."
        )

    return extracted_data
