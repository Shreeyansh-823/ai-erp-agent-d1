from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from typing import Optional

from app.agents.document_agent import extract_text_from_file
from app.agents.reasoning_agent import extract_invoice, check_anomalies
from app.services.business_central import create_purchase_invoice
from app.services.storage import save_file
from app.utils.validators import validate_invoice

router = APIRouter(prefix="/invoices", tags=["Invoice Agent"])


@router.post("/process")
async def process_invoice(
    file: Optional[UploadFile] = File(None),
    raw_text: Optional[str] = Form(None),
    post_to_bc: bool = Form(False),
):
    """
    Upload an invoice (PDF / image / text) OR paste raw text.
    Claude extracts the data, validates it, and optionally posts to Business Central.
    """
    if not file and not raw_text:
        raise HTTPException(400, "Provide either a file or raw_text.")

    # 1. Extract text from file
    if file:
        file_bytes = await file.read()
        await save_file(file.filename, file_bytes)
        text = await extract_text_from_file(
            file_bytes, file.filename, file.content_type or ""
        )
    else:
        text = raw_text

    # 2. LLM extraction
    invoice = await extract_invoice(text)

    # 3. Validate
    issues = validate_invoice(invoice)

    # 4. Anomaly check
    anomaly_result = await check_anomalies(invoice.model_dump())

    # 5. Post to BC (or demo)
    bc_result = None
    if post_to_bc:
        bc_result = await create_purchase_invoice(invoice)

    return {
        "extracted": invoice.model_dump(),
        "validation_issues": issues,
        "anomaly_check": anomaly_result,
        "bc_result": bc_result.model_dump() if bc_result else None,
    }


@router.post("/extract-only")
async def extract_invoice_only(
    file: Optional[UploadFile] = File(None),
    raw_text: Optional[str] = Form(None),
):
    """Extract invoice data without posting to BC."""
    if not file and not raw_text:
        raise HTTPException(400, "Provide either a file or raw_text.")

    if file:
        file_bytes = await file.read()
        text = await extract_text_from_file(
            file_bytes, file.filename, file.content_type or ""
        )
    else:
        text = raw_text

    invoice = await extract_invoice(text)
    issues = validate_invoice(invoice)
    return {"extracted": invoice.model_dump(), "validation_issues": issues}
