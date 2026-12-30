
import sqlite3
import re
from pathlib import Path

DB_PATH = Path(__file__).with_name("invoices.db")


def normalize_text(value):
    """Normalize text before comparing invoice details."""
    if not value:
        return ""

    return re.sub(r"\s+", " ", str(value).strip()).casefold()


def initialize_database():
    """Create the invoice database if it does not exist."""

    with sqlite3.connect(DB_PATH) as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS invoices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                vendor_name TEXT NOT NULL,
                invoice_number TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(vendor_name, invoice_number)
            )
        """)


def check_duplicate(invoice):
    """Check whether this vendor and invoice number already exist."""

    vendor = normalize_text(invoice.get("vendor_name"))
    invoice_number = normalize_text(invoice.get("invoice_number"))

    if not vendor or not invoice_number:
        return {
            "is_duplicate": False,
            "message": "Cannot check duplicates: vendor name or invoice number is missing."
        }

    initialize_database()

    with sqlite3.connect(DB_PATH) as connection:
        existing = connection.execute(
            """
            SELECT id FROM invoices
            WHERE vendor_name = ? AND invoice_number = ?
            """,
            (vendor, invoice_number)
        ).fetchone()

    if existing:
        return {
            "is_duplicate": True,
            "message": "Duplicate invoice detected! This vendor and invoice number already exist."
        }

    return {
        "is_duplicate": False,
        "message": "No matching invoice found in the database."
    }


def save_invoice(invoice):
    """Save a reviewed invoice to the database."""

    vendor = normalize_text(invoice.get("vendor_name"))
    invoice_number = normalize_text(invoice.get("invoice_number"))

    if not vendor or not invoice_number:
        return False, "Cannot save: vendor name or invoice number is missing."

    initialize_database()

    try:
        with sqlite3.connect(DB_PATH) as connection:
            connection.execute(
                """
                INSERT INTO invoices (vendor_name, invoice_number)
                VALUES (?, ?)
                """,
                (vendor, invoice_number)
            )

        return True, "Invoice saved successfully."

    except sqlite3.IntegrityError:
        return False, "This invoice is already registered."
