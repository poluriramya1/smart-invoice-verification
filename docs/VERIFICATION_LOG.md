# Invoice Verification – Test Log

## Project
**The Invoice That Almost Got Paid**

## Testing Objective
To verify that the invoice verification application correctly extracts invoice information, validates arithmetic, detects duplicate invoices, and identifies cases requiring human review.

## Test Environment
- Python
- Streamlit
- Google Gemini API
- SQLite
- Local testing mode
- Synthetic invoice documents

## Test Case 1: Normal Invoice

**Invoice:** Northstar Office Supplies Ltd.  
**Invoice Number:** NS-2026-1042

| Check | Expected Result | Actual Result |
|---|---|---|
| Required fields | Present | PASS |
| Line-item sum | 185.00 | PASS |
| Subtotal + tax | 203.50 | PASS |
| Duplicate detection | No duplicate | PASS |
| Registration | Allowed | PASS |

**Final Result:** PASS

The invoice passed all automated checks and was successfully registered.

## Test Case 2: Incorrect Subtotal

**Invoice:** Cedar Lane Cleaning Co.  
**Invoice Number:** CLC-7781

| Check | Expected Result | Actual Result |
|---|---|---|
| Required fields | Present | PASS |
| Line-item sum | 150.00 | PASS |
| Stated subtotal | 160.00 | MISMATCH DETECTED |
| Subtotal + tax | 176.00 | PASS |
| Duplicate detection | No duplicate | PASS |
| Registration | Blocked | PASS |

**Final Result:** PASS

The application identified a subtotal mismatch of 10.00 and required human review.

## Test Case 3: Duplicate Invoice

**Invoice:** Blue River IT Services  
**Invoice Number:** BR-IT-5509

| Check | Expected Result | Actual Result |
|---|---|---|
| Required fields | Present | PASS |
| Line-item sum | 550.00 | PASS |
| Subtotal + tax | 605.00 | PASS |
| Duplicate detection | Duplicate found | PASS |
| Registration | Blocked | PASS |

**Final Result:** PASS

The application detected that the invoice was already registered and prevented duplicate registration.

## Test Case 4: Unclear Invoice

**Invoice:** Harbor Maintenance Services  
**Invoice Number:** HM-26-??

**Planned checks:**
- Unclear invoice number.
- Unreadable invoice date.
- Missing or uncertain values.
- Human review requirement.

**Status:** Pending execution.

## Test Case 5: Non-Invoice Document

**Document:** Assessment Scorecard

**Planned checks:**
- Upload a document that is not an invoice.
- Check whether required invoice information is missing.
- Verify that the application does not treat incomplete information as a verified invoice.

**Status:** Pending execution.

## Test Case 6: Gemini PDF Extraction

**Document:** 01_normal_invoice.pdf

**Expected checks:**
- Extract vendor and invoice number.
- Extract dates and currency.
- Extract line items and totals.
- Validate extracted arithmetic.

**Actual result:** Gemini API returned HTTP 503 (UNAVAILABLE) due to temporary service demand.

**Status:** Pending successful API retry.

## Overall Testing Summary

Three local test scenarios have been executed successfully:

1. Normal invoice validation and registration.
2. Incorrect subtotal detection.
3. Duplicate invoice detection.

Additional document and live Gemini extraction tests remain pending.

All test documents are synthetic and contain fictitious invoice information.