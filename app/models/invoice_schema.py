from pydantic import BaseModel, field_validator
from typing import Optional
from datetime import date
import re


class InvoiceLineItem(BaseModel):
    description: str
    quantity: float = 1.0
    unit_price: float
    amount: float
    unit_of_measure: Optional[str] = "PCS"


class ExtractedInvoice(BaseModel):
    vendor_name: str
    vendor_tax_id: Optional[str] = None
    invoice_number: str
    invoice_date: Optional[str] = None
    due_date: Optional[str] = None
    currency: str = "INR"
    subtotal: Optional[float] = None
    tax_amount: Optional[float] = None
    total_amount: float
    line_items: list[InvoiceLineItem] = []
    notes: Optional[str] = None
    raw_text_preview: Optional[str] = None

    @field_validator("invoice_number")
    @classmethod
    def clean_invoice_number(cls, v: str) -> str:
        return re.sub(r"\s+", "-", v.strip())


class BCPurchaseInvoicePayload(BaseModel):
    """Exact shape that Business Central OData API expects."""
    vendorNumber: str
    vendorInvoiceNumber: str
    invoiceDate: str
    dueDate: Optional[str] = None
    currencyCode: str = "INR"
    purchaseInvoiceLines: list[dict] = []
