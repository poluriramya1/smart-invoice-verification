# The Invoice That Almost Got Paid

### AI-Powered Invoice Extraction and Verification System

## 1. Problem Statement

City council accounts teams receive invoices in different formats, including PDFs and scanned documents. Manually reviewing these invoices can be time-consuming and may result in missed errors, incorrect calculations, or duplicate invoice submissions.

This project provides a web-based invoice verification tool that uses AI to extract invoice information and deterministic validation to identify potential issues before registration.

The application supports human review and does not automatically approve payments.

## 2. Key Features

- **Invoice Upload:** Upload PDF and supported image formats.
- **AI-Powered Extraction:** Extract vendor details, invoice numbers, dates, line items, currency, tax, subtotal, and grand total using Google Gemini.
- **Data Validation:** Check required fields and date formats.
- **Arithmetic Verification:** Compare line-item calculations with the stated subtotal and verify subtotal plus tax against the grand total.
- **Duplicate Detection:** Identify previously registered invoices using vendor name and invoice number.
- **Human Review:** Allow clerks to inspect and correct extracted information.
- **Registration Control:** Prevent registration when validation issues or duplicate conflicts remain.
- **Local Testing Mode:** Test predefined invoice scenarios without making Gemini API requests.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| User Interface | Streamlit |
| AI Extraction | Google Gemini API |
| PDF Processing | PyMuPDF |
| Image Processing | Pillow |
| Database | SQLite |
| Data Validation | Python Decimal and datetime |
| Environment Variables | python-dotenv |
| Testing | pytest |

## 4. System Workflow

1. The user uploads an invoice.
2. The application processes the PDF or image.
3. Gemini extracts invoice information.
4. Python validates required fields, dates, and arithmetic.
5. SQLite checks for duplicate invoices.
6. The clerk reviews and corrects extracted information.
7. The application validates the corrected information again.
8. Only invoices that pass automated checks and duplicate detection can be registered.

**Important:** Registration records an invoice for tracking. It does not authorize or approve payment.

## 5. Project Structure

```text
smart-invoice-verification/
│
├── app.py
├── extractor.py
├── validator.py
├── duplicate_checker.py
├── requirements.txt
├── .env
├── .gitignore
│
├── docs/
│   ├── VERIFICATION_LOG.md
│   └── QUESTIONS_AND_ASSUMPTIONS.md
│
├── sample_invoices/
│   ├── 01_normal_invoice.pdf
│   ├── 02_unclear_invoice.pdf
│   ├── 03_incorrect_total_invoice.pdf
│   ├── 04_duplicate_invoice_A.pdf
│   ├── 05_duplicate_invoice_B.pdf
│   └── 06_non_invoice_scorecard.pdf
│
└── tests/
    └── test_validator.py
```

## 6. Installation and Setup

### Prerequisites

- Python 3.10 or later
- A Google Gemini API key
- Git

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd smart-invoice-verification
```

### Step 2: Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_actual_api_key
```

Keep your API key private. Never commit `.env` to GitHub.

### Step 5: Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 7. Testing

The project includes predefined test scenarios:

| Scenario | Expected Behaviour |
|---|---|
| Normal invoice | Pass validation |
| Unclear invoice | Require human review |
| Incorrect subtotal | Detect arithmetic mismatch |
| Duplicate invoice | Detect existing registration |
| Second duplicate copy | Identify duplicate submission |
| Non-invoice document | Identify missing invoice information |

Local testing mode allows validation and duplicate detection to be tested without Gemini API calls.

Refer to `docs/VERIFICATION_LOG.md` for actual test results and pending tests.

## 8. Validation Rules

The application checks:

- Vendor name availability.
- Invoice number availability.
- Invoice date validity.
- Currency availability.
- Grand total availability.
- Line-item arithmetic.
- Line-item sum against subtotal.
- Subtotal plus tax against grand total.
- Duplicate vendor and invoice number combinations.

A rounding tolerance of 0.01 is used for monetary comparisons.

## 9. Questions and Assumptions

The project's design decisions, assumptions, limitations, and future improvements are documented in:

`docs/QUESTIONS_AND_ASSUMPTIONS.md`

## 10. Limitations

- AI extraction may produce incorrect results for unclear or poor-quality documents.
- Gemini API availability and usage limits may affect extraction.
- Duplicate detection depends on vendor name and invoice number.
- SQLite is intended for this prototype.
- Human verification is required before a payment decision.
- The prototype is not integrated with a live accounting or payment platform.

## 11. Future Enhancements

- Field-level AI confidence scores.
- Improved handwritten invoice recognition.
- More advanced duplicate detection.
- User authentication and role-based access.
- Audit logs for reviewer corrections.
- Integration with accounting systems.
- Production-ready shared database support.

## 12. Responsible Use

This application is a decision-support system. AI-generated information must be checked against the original invoice.

No invoice is automatically approved for payment. Final decisions remain with authorized human reviewers.

## 13. Project Status

The core application, local validation workflow, arithmetic checks, duplicate detection, and human review process have been implemented.

Additional PDF extraction and document test scenarios are being verified.

---

**Project:** The Invoice That Almost Got Paid  
**Category:** AI / Automation / Financial Document Verification  
**Built with:** Python, Streamlit, Google Gemini, and SQLite