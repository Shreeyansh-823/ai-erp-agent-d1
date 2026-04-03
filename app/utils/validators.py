from app.models.invoice_schema import ExtractedInvoice
from app.models.sales_order_schema import ExtractedSalesOrder


def validate_invoice(inv: ExtractedInvoice) -> list[str]:
    issues = []
    if not inv.vendor_name:
        issues.append("Vendor name is missing.")
    if not inv.invoice_number:
        issues.append("Invoice number is missing.")
    if inv.total_amount <= 0:
        issues.append("Total amount must be greater than zero.")
    for i, li in enumerate(inv.line_items):
        expected = round(li.quantity * li.unit_price, 2)
        if abs(expected - li.amount) > 1:
            issues.append(
                f"Line {i+1} amount mismatch: {li.quantity} × {li.unit_price} "
                f"= {expected}, but amount is {li.amount}."
            )
    return issues


def validate_sales_order(order: ExtractedSalesOrder) -> list[str]:
    issues = []
    if not order.customer_name:
        issues.append("Customer name is missing.")
    if not order.line_items:
        issues.append("Sales order has no line items.")
    return issues
