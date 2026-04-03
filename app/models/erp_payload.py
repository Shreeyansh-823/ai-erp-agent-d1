from pydantic import BaseModel
from typing import Optional, Any


class ERPPostResult(BaseModel):
    success: bool
    mode: str                      # "live" | "demo"
    entity_type: str               # "purchase_invoice" | "sales_order"
    bc_record_id: Optional[str] = None
    bc_record_number: Optional[str] = None
    payload_sent: Optional[dict] = None
    error: Optional[str] = None
    message: str = ""
