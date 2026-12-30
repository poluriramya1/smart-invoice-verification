
import streamlit as st

from extractor import extract_invoice
from validator import validate_invoice
from duplicate_checker import check_duplicate, save_invoice


# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Smart Invoice Verification",
    page_icon="📄",
    layout="wide"
)

st.title("📄 Smart Invoice Verification System")

st.write(
    "An AI-powered invoice verification system that extracts invoice "
    "details, validates calculations, detects duplicates and identifies "
    "invoices requiring human review."
)

st.info(
    "This system assists accounts clerks. It does not approve invoices "
    "or authorize payments."
)


# ==========================================
# 2. SESSION STATE INITIALIZATION
# ==========================================

if "invoice_result" not in st.session_state:
    st.session_state["invoice_result"] = None

if "reviewed_invoice" not in st.session_state:
    st.session_state["reviewed_invoice"] = None

if "invoice_revision" not in st.session_state:
    st.session_state["invoice_revision"] = 0


def clear_review_results():
    """Clear previous review results when loading a new invoice."""

    st.session_state["reviewed_invoice"] = None

    for key in [
        "reviewed_validation",
        "reviewed_duplicate"
    ]:
        st.session_state.pop(key, None)


def load_invoice(invoice):
    """Load a new invoice and reset previous editing state."""

    st.session_state["invoice_result"] = invoice
    st.session_state["invoice_revision"] += 1

    clear_review_results()


# ==========================================
# 3. LOCAL TEST INVOICE DATA
# ==========================================

sample_invoices = {

    "Normal Invoice": {
        "vendor_name": "Northstar Office Supplies Ltd.",
        "invoice_number": "NS-2026-1042",
        "invoice_date": "2026-12-10",
        "due_date": "2027-01-09",
        "currency": "USD",
        "subtotal": 185,
        "tax": 18.50,
        "total": 203.50,

        "line_items": [
            {
                "description": "Paper",
                "quantity": 10,
                "unit_price": 8.5,
                "amount": 85
            },
            {
                "description": "Pens",
                "quantity": 12,
                "unit_price": 7,
                "amount": 84
            },
            {
                "description": "Folders",
                "quantity": 4,
                "unit_price": 4,
                "amount": 16
            }
        ],

        "extraction_warnings": []
    },

    "Incorrect Total Invoice": {
        "vendor_name": "Cedar Lane Cleaning Co.",
        "invoice_number": "CLC-7781",
        "invoice_date": "2026-12-12",
        "due_date": "2027-01-11",
        "currency": "USD",
        "subtotal": 160,
        "tax": 16,
        "total": 176,

        "line_items": [
            {
                "description": "Office cleaning - weekly",
                "quantity": 2,
                "unit_price": 50,
                "amount": 100
            },
            {
                "description": "Window cleaning",
                "quantity": 1,
                "unit_price": 50,
                "amount": 50
            }
        ],

        "extraction_warnings": [
            "Line items total $150.00, but stated subtotal is $160.00."
        ]
    },

    "Duplicate Invoice": {
        "vendor_name": "Blue River IT Services",
        "invoice_number": "BR-IT-5509",
        "invoice_date": "2026-12-14",
        "due_date": "2027-01-13",
        "currency": "USD",
        "subtotal": 550,
        "tax": 55,
        "total": 605,

        "line_items": [
            {
                "description": "Network support service",
                "quantity": 1,
                "unit_price": 420,
                "amount": 420
            },
            {
                "description": "Router configuration",
                "quantity": 2,
                "unit_price": 65,
                "amount": 130
            }
        ],

        "extraction_warnings": []
    }
}


# ==========================================
# 4. UPLOAD OR LOCAL TESTING MODE
# ==========================================

st.divider()
st.subheader("1. Upload Invoice")

testing_mode = st.checkbox(
    "Use local testing mode (no Gemini API calls)"
)

if testing_mode:

    st.info(
        "Local testing mode is enabled. "
        "No Gemini API requests will be made."
    )

    sample_choice = st.selectbox(
        "Choose a test invoice",
        list(sample_invoices.keys())
    )

    if st.button("Load Test Invoice", type="primary"):

        load_invoice(sample_invoices[sample_choice])

        st.success(
            f"{sample_choice} loaded successfully!"
        )

else:

    uploaded_file = st.file_uploader(
        "Choose an invoice PDF or image",
        type=["pdf", "png", "jpg", "jpeg", "webp"]
    )

    if uploaded_file:

        st.success(f"Uploaded: {uploaded_file.name}")

        if st.button("Extract Invoice Details", type="primary"):

            load_invoice(None)

            with st.spinner(
                "Extracting invoice information using Gemini..."
            ):

                try:

                    result = extract_invoice(
                        uploaded_file.getvalue(),
                        uploaded_file.name
                    )

                    st.session_state["invoice_result"] = result

                    st.success("Invoice extracted successfully!")

                except Exception as error:

                    st.error(
                        f"Extraction failed: {error}"
                    )


# ==========================================
# 5. DISPLAY EXTRACTED INVOICE
# ==========================================

if st.session_state["invoice_result"] is not None:

    result = st.session_state["invoice_result"]

    revision = st.session_state["invoice_revision"]

    st.divider()

    st.subheader("2. Extracted Invoice Information")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Vendor:**", result.get("vendor_name"))
        st.write("**Invoice Number:**", result.get("invoice_number"))
        st.write("**Invoice Date:**", result.get("invoice_date"))

    with col2:
        st.write("**Due Date:**", result.get("due_date"))
        st.write("**Currency:**", result.get("currency"))
        st.write("**Grand Total:**", result.get("total"))


    # ======================================
    # 6. ORIGINAL EXTRACTION VALIDATION
    # ======================================

    st.divider()

    st.subheader("3. Initial Invoice Verification")

    initial_validation = validate_invoice(result)

    initial_duplicate = check_duplicate(result)

    col1, col2 = st.columns(2)

    with col1:

        st.markdown("**Data and Arithmetic Validation**")

        if initial_validation["status"] == "PASS":
            st.success("PASS")
        else:
            st.warning("REVIEW REQUIRED")

        for check in initial_validation["checks"]:
            st.write(f"✅ {check}")

        for issue in initial_validation["issues"]:
            st.error(issue)

    with col2:

        st.markdown("**Duplicate Detection**")

        if initial_duplicate["is_duplicate"]:
            st.error("DUPLICATE DETECTED")
        else:
            st.success("NO DUPLICATE FOUND")

        st.write(initial_duplicate["message"])


    # ======================================
    # 7. HUMAN REVIEW FORM
    # ======================================

    st.divider()

    st.subheader("4. Human Review and Correction")

    st.caption(
        "Compare the extracted information with the original invoice "
        "and correct any mistakes."
    )

    with st.form("invoice_review_form"):

        vendor = st.text_input(
            "Vendor Name",
            value=result.get("vendor_name") or ""
        )

        invoice_number = st.text_input(
            "Invoice Number",
            value=result.get("invoice_number") or ""
        )

        invoice_date = st.text_input(
            "Invoice Date",
            value=result.get("invoice_date") or ""
        )

        due_date = st.text_input(
            "Due Date",
            value=result.get("due_date") or ""
        )

        currency = st.text_input(
            "Currency",
            value=result.get("currency") or ""
        )

        col1, col2, col3 = st.columns(3)

        with col1:
            subtotal = st.text_input(
                "Subtotal",
                value=str(result.get("subtotal") or "")
            )

        with col2:
            tax = st.text_input(
                "Tax",
                value=str(result.get("tax") or "")
            )

        with col3:
            total = st.text_input(
                "Grand Total",
                value=str(result.get("total") or "")
            )

        st.markdown("### Edit Line Items")

        edited_line_items = []

        for index, item in enumerate(result.get("line_items", [])):

            st.markdown(f"**Item {index + 1}**")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                description = st.text_input(
                    "Description",
                    value=item.get("description") or "",
                    key=f"description_{revision}_{index}"
                )

            with col2:
                quantity = st.text_input(
                    "Quantity",
                    value=str(item.get("quantity") or ""),
                    key=f"quantity_{revision}_{index}"
                )

            with col3:
                unit_price = st.text_input(
                    "Unit Price",
                    value=str(item.get("unit_price") or ""),
                    key=f"unit_price_{revision}_{index}"
                )

            with col4:
                amount = st.text_input(
                    "Amount",
                    value=str(item.get("amount") or ""),
                    key=f"amount_{revision}_{index}"
                )

            edited_line_items.append({
                "description": description,
                "quantity": quantity,
                "unit_price": unit_price,
                "amount": amount
            })

        submitted = st.form_submit_button(
            "Validate Reviewed Invoice",
            type="primary"
        )


    # ======================================
    # 8. VALIDATE EDITED INVOICE
    # ======================================

    if submitted:

        reviewed_invoice = {
            "vendor_name": vendor,
            "invoice_number": invoice_number,
            "invoice_date": invoice_date,
            "due_date": due_date,
            "currency": currency,
            "subtotal": subtotal,
            "tax": tax,
            "total": total,
            "line_items": edited_line_items
        }

        reviewed_validation = validate_invoice(
            reviewed_invoice
        )

        reviewed_duplicate = check_duplicate(
            reviewed_invoice
        )

        st.session_state["reviewed_invoice"] = reviewed_invoice

        st.session_state["reviewed_validation"] = reviewed_validation

        st.session_state["reviewed_duplicate"] = reviewed_duplicate


    # ======================================
    # 9. UPDATED VERIFICATION RESULTS
    # ======================================

    if st.session_state.get("reviewed_invoice") is not None:

        reviewed_invoice = st.session_state["reviewed_invoice"]

        reviewed_validation = st.session_state["reviewed_validation"]

        reviewed_duplicate = st.session_state["reviewed_duplicate"]

        st.divider()

        st.subheader("5. Updated Verification Results")

        col1, col2 = st.columns(2)

        with col1:

            st.markdown("**Edited Data Validation**")

            if reviewed_validation["status"] == "PASS":
                st.success("PASS")
            else:
                st.warning("REVIEW REQUIRED")

            for check in reviewed_validation["checks"]:
                st.write(f"✅ {check}")

            for issue in reviewed_validation["issues"]:
                st.error(issue)

        with col2:

            st.markdown("**Duplicate Detection**")

            if reviewed_duplicate["is_duplicate"]:
                st.error("DUPLICATE DETECTED")
            else:
                st.success("NO DUPLICATE FOUND")

            st.write(reviewed_duplicate["message"])


        # ==================================
        # 10. OVERALL ASSESSMENT
        # ==================================

        st.divider()

        st.subheader("6. Final Invoice Assessment")

        requires_review = (
            reviewed_validation["status"] != "PASS"
            or reviewed_duplicate["is_duplicate"]
        )

        if requires_review:

            st.warning("HUMAN REVIEW REQUIRED")

            if reviewed_validation["issues"]:
                st.write("- Validation or arithmetic issues remain.")

            if reviewed_duplicate["is_duplicate"]:
                st.write("- Duplicate invoice detected.")

        else:

            st.success("NO AUTOMATED CHECKS FAILED")

            st.write(
                "The corrected invoice passed the automated checks. "
                "An authorized clerk must still review the original "
                "invoice and make the final decision."
            )

        st.caption(
            "AI extraction warnings are shown in the original extraction "
            "results. They must be checked against the original document. "
            "Corrected values are validated independently."
        )


        # ==================================
        # 11. REGISTER REVIEWED INVOICE
        # ==================================

        st.divider()

        st.subheader("7. Register Reviewed Invoice")

        if requires_review:

            st.warning(
                "Registration is disabled. Resolve the validation "
                "issues or duplicate conflict and validate again."
            )

        else:

            st.info(
                "Automated checks have passed. Registration records "
                "the invoice for tracking; it does not approve payment."
            )

            if st.button("Register Reviewed Invoice"):

                # Check duplicate again immediately before saving
                latest_duplicate = check_duplicate(
                    reviewed_invoice
                )

                if latest_duplicate["is_duplicate"]:

                    st.error(
                        "Registration blocked: this invoice "
                        "already exists."
                    )

                else:

                    success, message = save_invoice(
                        reviewed_invoice
                    )

                    if success:

                        st.success(message)

                    else:

                        st.error(message)


    # ======================================
    # 12. AI EXTRACTION WARNINGS
    # ======================================

    extraction_warnings = result.get("extraction_warnings") or []

    if extraction_warnings:

        st.divider()

        st.subheader("AI Extraction Warnings")

        for warning in extraction_warnings:
            st.warning(warning)

    # ======================================
    # 13. RAW EXTRACTION JSON
    # ======================================

    with st.expander("View Raw Extraction JSON"):
        st.json(result)
