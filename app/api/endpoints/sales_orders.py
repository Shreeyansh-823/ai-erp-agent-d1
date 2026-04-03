from fastapi import APIRouter, UploadFile, File, HTTPException, Form
from typing import Optional

from app.agents.document_agent import extract_text_from_file
from app.agents.reasoning_agent import extract_sales_order
from app.services.business_central import create_sales_order
from app.services.storage import save_file
from app.utils.validators import validate_sales_order

router = APIRouter(prefix="/sales-orders", tags=["Sales Order Agent"])


@router.post("/process")
async def process_sales_order(
    file: Optional[UploadFile] = File(None),
    raw_text: Optional[str] = Form(None),
    post_to_bc: bool = Form(False),
):
    """
    Upload an order document OR paste raw order text (email, WhatsApp message, etc.)
    Claude extracts the data and optionally posts to Business Central.
    """
    if not file and not raw_text:
        raise HTTPException(400, "Provide either a file or raw_text.")

    if file:
        file_bytes = await file.read()
        await save_file(file.filename, file_bytes)
        text = await extract_text_from_file(
            file_bytes, file.filename, file.content_type or ""
        )
    else:
        text = raw_text

    order = await extract_sales_order(text)
    issues = validate_sales_order(order)

    bc_result = None
    if post_to_bc:
        bc_result = await create_sales_order(order)

    return {
        "extracted": order.model_dump(),
        "validation_issues": issues,
        "bc_result": bc_result.model_dump() if bc_result else None,
    }


@router.post("/extract-only")
async def extract_order_only(
    file: Optional[UploadFile] = File(None),
    raw_text: Optional[str] = Form(None),
):
    """Extract sales order data without posting to BC."""
    if not file and not raw_text:
        raise HTTPException(400, "Provide either a file or raw_text.")

    if file:
        file_bytes = await file.read()
        text = await extract_text_from_file(
            file_bytes, file.filename, file.content_type or ""
        )
    else:
        text = raw_text

    order = await extract_sales_order(text)
    issues = validate_sales_order(order)
    return {"extracted": order.model_dump(), "validation_issues": issues}
