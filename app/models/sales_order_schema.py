from pydantic import BaseModel, field_validator
from typing import Optional


class SalesOrderLineItem(BaseModel):
    item_description: str
    quantity: float
    unit_price: Optional[float] = None
    unit_of_measure: Optional[str] = "PCS"


class ExtractedSalesOrder(BaseModel):
    customer_name: str
    customer_email: Optional[str] = None
    customer_phone: Optional[str] = None
    order_date: Optional[str] = None
    requested_delivery_date: Optional[str] = None
    delivery_address: Optional[str] = None
    currency: str = "INR"
    line_items: list[SalesOrderLineItem] = []
    special_instructions: Optional[str] = None
    urgency: Optional[str] = "normal"
    raw_text_preview: Optional[str] = None


class BCSalesOrderPayload(BaseModel):
    """Exact shape that Business Central OData API expects."""
    customerNumber: str
    orderDate: str
    requestedDeliveryDate: Optional[str] = None
    currencyCode: str = "INR"
    salesOrderLines: list[dict] = []
