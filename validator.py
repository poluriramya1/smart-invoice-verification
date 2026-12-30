from decimal import Decimal, InvalidOperation
from datetime import datetime


TOLERANCE = Decimal("0.01")


def to_decimal(value):
    """Convert a value into Decimal safely."""
    if value is None or value == "":
        return None

    try:
        cleaned = str(value).replace(",", "").replace("$", "").strip()
        return Decimal(cleaned)
    except (InvalidOperation, ValueError):
        return None


def parse_date(value):
    """Convert common date formats into a date object."""
    if not value:
        return None

    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%m/%d/%Y",
        "%d/%m/%Y",
        "%d %b %Y",
        "%B %d, %Y"
    ]

    for date_format in formats:
        try:
            return datetime.strptime(str(value).strip(), date_format).date()
        except ValueError:
            continue

    return None


def validate_invoice(invoice):
    """
    Validate extracted invoice information.

    Returns:
        Dictionary containing validation status and issues.
    """

    issues = []
    checks = []

    # 1. Check required fields
    required_fields = [
        "vendor_name",
        "invoice_number",
        "invoice_date",
        "currency",
        "total"
    ]

    for field in required_fields:
        value = invoice.get(field)

        if value is None or str(value).strip() == "":
            issues.append(f"Missing required field: {field}")
        else:
            checks.append(f"{field} is present.")

    # 2. Validate invoice date
    invoice_date = parse_date(invoice.get("invoice_date"))
    due_date_value = invoice.get("due_date")

    if invoice.get("invoice_date") and not invoice_date:
        issues.append("Invoice date is invalid or unreadable.")

    if due_date_value:
        due_date = parse_date(due_date_value)

        if not due_date:
            issues.append("Due date is invalid or unreadable.")
        elif invoice_date and due_date < invoice_date:
            issues.append("Due date is earlier than invoice date.")

    # 3. Validate line items
    line_items = invoice.get("line_items") or []

    if not line_items:
        issues.append("No line items were extracted.")

    calculated_subtotal = Decimal("0")
    all_line_amounts_available = bool(line_items)

    for index, item in enumerate(line_items, start=1):

        quantity = to_decimal(item.get("quantity"))
        unit_price = to_decimal(item.get("unit_price"))
        amount = to_decimal(item.get("amount"))

        if quantity is None or unit_price is None or amount is None:
            issues.append(
                f"Line item {index} has missing or invalid numeric values."
            )
            all_line_amounts_available = False
            continue

        expected_amount = quantity * unit_price

        if abs(expected_amount - amount) > TOLERANCE:
            issues.append(
                f"Line item {index} amount mismatch: "
                f"expected {expected_amount}, found {amount}."
            )

        calculated_subtotal += amount

    # 4. Compare line-item sum with subtotal
    subtotal = to_decimal(invoice.get("subtotal"))

    if subtotal is None:
        issues.append("Subtotal is missing or invalid.")

    elif all_line_amounts_available:
        if abs(calculated_subtotal - subtotal) > TOLERANCE:
            issues.append(
                f"Subtotal mismatch: line items add up to "
                f"{calculated_subtotal}, but invoice shows {subtotal}."
            )
        else:
            checks.append("Line-item sum matches the subtotal.")

    # 5. Check tax and grand total
    tax = to_decimal(invoice.get("tax"))
    total = to_decimal(invoice.get("total"))

    if invoice.get("tax") is not None and tax is None:
        issues.append("Tax value is invalid.")

    if total is None:
        issues.append("Grand total is missing or invalid.")

    elif subtotal is not None and tax is not None:
        expected_total = subtotal + tax

        if abs(expected_total - total) > TOLERANCE:
            issues.append(
                f"Grand total mismatch: expected {expected_total}, "
                f"but invoice shows {total}."
            )
        else:
            checks.append("Subtotal plus tax matches the grand total.")

    # 6. Determine validation status
    status = "PASS" if not issues else "REVIEW REQUIRED"

    return {
        "status": status,
        "issues": issues,
        "checks": checks
    }