# Questions and Assumptions

## Project
**The Invoice That Almost Got Paid**

## 1. Problem Understanding

The city council accounts team receives invoices in different formats, including PDFs and scanned documents.

Manually checking every invoice can be time-consuming and may lead to errors such as:
- Missing invoice information.
- Incorrect invoice totals.
- Duplicate invoice submissions.
- Unclear or unreadable invoice details.

The proposed application helps clerks extract invoice information and identify invoices that need further attention.

## 2. Questions Considered

### Q1. Should every uploaded document be treated as an invoice?

No. The application checks for essential invoice fields. Documents with missing or unclear information require human review.

### Q2. Should the application automatically approve payments?

No. The application only assists with extraction and verification. An authorized clerk makes the final decision.

### Q3. How should duplicate invoices be identified?

The application compares normalized vendor names and invoice numbers against previously registered invoices using an SQLite database.

### Q4. What happens when invoice calculations do not match?

The application reports arithmetic mismatches and prevents registration until the issues are resolved and the reviewed invoice passes validation.

### Q5. What happens when extracted information is unclear?

The clerk can compare the extracted information with the original document and correct the values before validating again.

### Q6. What happens if AI extraction is unavailable?

The application should display an error rather than silently treating the invoice as successfully extracted. Local testing mode is also available for testing the validation workflow without API calls.

## 3. Assumptions

1. Uploaded documents are PDF or supported image files.
2. Invoice information may be printed, scanned, or partially unclear.
3. Vendor name and invoice number are used as the primary duplicate identification fields.
4. Monetary calculations allow a small rounding tolerance of 0.01.
5. The invoice currency is retained as extracted rather than automatically converted.
6. Human reviewers have access to the original invoice.
7. Only reviewed invoices that pass the automated checks and duplicate check can be registered.
8. Registration means recording an invoice for tracking, not approving payment.
9. Synthetic invoices are used for development and testing.
10. The initial prototype uses SQLite for local persistence.

## 4. Limitations

- AI extraction may misinterpret unclear scans or handwritten information.
- Duplicate detection depends on vendor name and invoice number.
- Different invoice formats may produce inconsistent extraction results.
- Gemini API availability and free-tier quotas can affect extraction.
- SQLite is suitable for this prototype but may need replacement with a shared database for production use.
- The application does not connect to a real accounting or payment system.
- Human review remains necessary before any payment decision.

## 5. Future Improvements

- Improve support for handwritten and low-quality scanned invoices.
- Add confidence scores for extracted fields.
- Support additional duplicate detection methods.
- Maintain a detailed audit trail of corrections and reviewer decisions.
- Add authentication and role-based access control.
- Integrate with an organization's accounting system.

## Conclusion

The application is designed as a decision-support tool for invoice verification. It combines AI-assisted extraction, deterministic validation, duplicate detection, and human review to help reduce invoice processing errors.