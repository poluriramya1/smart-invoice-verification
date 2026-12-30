
from validator import validate_invoice


def valid_invoice():
    return {
        "vendor_name": "Northstar Office Supplies Ltd.",
        "invoice_number": "NS-2026-1042",
        "invoice_date": "2026-12-10",
        "due_date": "2027-01-09",
        "currency": "USD",
        "line_items": [
            {
                "description": "Paper",
                "quantity": 10,
                "unit_price": 10.00,
                "amount": 100.00
            },
            {
                "description": "Ink",
                "quantity": 5,
                "unit_price": 17.00,
                "amount": 85.00
            }
        ],
        "subtotal": 185.00,
        "tax": 18.50,
        "total": 203.50
    }


def test_valid_invoice_passes():
    result = validate_invoice(valid_invoice())
    assert result["status"] == "PASS"


def test_missing_vendor_is_detected():
    invoice = valid_invoice()
    invoice["vendor_name"] = ""

    result = validate_invoice(invoice)

    assert result["status"] != "PASS"


def test_incorrect_subtotal_is_detected():
    invoice = valid_invoice()
    invoice["subtotal"] = 200.00

    result = validate_invoice(invoice)

    assert result["status"] != "PASS"


def test_incorrect_grand_total_is_detected():
    invoice = valid_invoice()
    invoice["total"] = 250.00

    result = validate_invoice(invoice)

    assert result["status"] != "PASS"
