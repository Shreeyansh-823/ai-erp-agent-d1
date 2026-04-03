import httpx
import uuid
import logging
from typing import Optional

from app.core.config import get_settings
from app.core.security import get_bc_access_token
from app.models.invoice_schema import ExtractedInvoice, BCPurchaseInvoicePayload
from app.models.sales_order_schema import ExtractedSalesOrder, BCSalesOrderPayload
from app.models.erp_payload import ERPPostResult

logger = logging.getLogger(__name__)


def _bc_base_url() -> str:
    s = get_settings()
    return (
        f"https://api.businesscentral.dynamics.com/v2.0/"
        f"{s.BC_TENANT_ID}/{s.BC_ENVIRONMENT}/api/v2.0/companies({s.BC_COMPANY_ID})"
    )


# ── Demo / Mock helpers ──────────────────────────────────────────────────────

def _mock_invoice_result(invoice: ExtractedInvoice) -> ERPPostResult:
    payload = {
        "vendorNumber": invoice.vendor_name[:10].upper().replace(" ", ""),
        "vendorInvoiceNumber": invoice.invoice_number,
        "invoiceDate": invoice.invoice_date or "2024-01-01",
        "currencyCode": invoice.currency,
        "totalAmount": invoice.total_amount,
        "lines": [li.model_dump() for li in invoice.line_items],
    }
    return ERPPostResult(
        success=True,
        mode="demo",
        entity_type="purchase_invoice",
        bc_record_id=str(uuid.uuid4()),
        bc_record_number=f"PI-{invoice.invoice_number}",
        payload_sent=payload,
        message=(
            "✅ Demo mode — no real BC connection. "
            "Add BC credentials to .env to post live."
        ),
    )


def _mock_sales_order_result(order: ExtractedSalesOrder) -> ERPPostResult:
    payload = {
        "customerNumber": order.customer_name[:10].upper().replace(" ", ""),
        "orderDate": order.order_date or "2024-01-01",
        "currencyCode": order.currency,
        "lines": [li.model_dump() for li in order.line_items],
    }
    return ERPPostResult(
        success=True,
        mode="demo",
        entity_type="sales_order",
        bc_record_id=str(uuid.uuid4()),
        bc_record_number=f"SO-{order.customer_name[:6].upper()}-001",
        payload_sent=payload,
        message=(
            "✅ Demo mode — no real BC connection. "
            "Add BC credentials to .env to post live."
        ),
    )


# ── Live BC calls ────────────────────────────────────────────────────────────

async def create_purchase_invoice(invoice: ExtractedInvoice) -> ERPPostResult:
    settings = get_settings()
    if not settings.bc_configured:
        return _mock_invoice_result(invoice)

    token = await get_bc_access_token()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    payload = BCPurchaseInvoicePayload(
        vendorNumber=invoice.vendor_name[:20],
        vendorInvoiceNumber=invoice.invoice_number,
        invoiceDate=invoice.invoice_date or "2024-01-01",
        dueDate=invoice.due_date,
        currencyCode=invoice.currency,
        purchaseInvoiceLines=[
            {
                "lineType": "Item",
                "description": li.description[:100],
                "quantity": li.quantity,
                "directUnitCost": li.unit_price,
            }
            for li in invoice.line_items
        ],
    )

    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(
            f"{_bc_base_url()}/purchaseInvoices",
            headers=headers,
            json=payload.model_dump(exclude_none=True),
        )
        resp.raise_for_status()
        data = resp.json()

    return ERPPostResult(
        success=True,
        mode="live",
        entity_type="purchase_invoice",
        bc_record_id=data.get("id"),
        bc_record_number=data.get("number"),
        payload_sent=payload.model_dump(),
        message="✅ Purchase invoice created in Business Central.",
    )


async def create_sales_order(order: ExtractedSalesOrder) -> ERPPostResult:
    settings = get_settings()
    if not settings.bc_configured:
        return _mock_sales_order_result(order)

    token = await get_bc_access_token()
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    payload = BCSalesOrderPayload(
        customerNumber=order.customer_name[:20],
        orderDate=order.order_date or "2024-01-01",
        requestedDeliveryDate=order.requested_delivery_date,
        currencyCode=order.currency,
        salesOrderLines=[
            {
                "lineType": "Item",
                "description": li.item_description[:100],
                "quantity": li.quantity,
                "unitPrice": li.unit_price or 0,
            }
            for li in order.line_items
        ],
    )

    async with httpx.AsyncClient(timeout=20) as client:
        resp = await client.post(
            f"{_bc_base_url()}/salesOrders",
            headers=headers,
            json=payload.model_dump(exclude_none=True),
        )
        resp.raise_for_status()
        data = resp.json()

    return ERPPostResult(
        success=True,
        mode="live",
        entity_type="sales_order",
        bc_record_id=data.get("id"),
        bc_record_number=data.get("number"),
        payload_sent=payload.model_dump(),
        message="✅ Sales order created in Business Central.",
    )


async def get_vendor_by_name(name: str) -> Optional[dict]:
    settings = get_settings()
    if not settings.bc_configured:
        return {"number": "V001", "displayName": name, "mode": "demo"}

    token = await get_bc_access_token()
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            f"{_bc_base_url()}/vendors?$filter=displayName eq '{name}'",
            headers=headers,
        )
        data = resp.json()
    values = data.get("value", [])
    return values[0] if values else None


async def check_item_inventory(item_description: str) -> Optional[dict]:
    settings = get_settings()
    if not settings.bc_configured:
        return {"number": "ITEM001", "description": item_description,
                "inventory": 100, "mode": "demo"}

    token = await get_bc_access_token()
    headers = {"Authorization": f"Bearer {token}"}
    async with httpx.AsyncClient(timeout=10) as client:
        resp = await client.get(
            f"{_bc_base_url()}/items?$filter=contains(description,'{item_description[:20]}')",
            headers=headers,
        )
        data = resp.json()
    values = data.get("value", [])
    return values[0] if values else None
