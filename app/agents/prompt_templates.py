INVOICE_EXTRACTION_PROMPT = """
You are an expert accountant and document analyst specialising in Indian business documents.

Your task: Extract ALL structured data from the invoice text below and return a single valid JSON object.

Rules:
- Extract every field you can find. Use null for missing fields.
- invoice_number: the vendor's invoice/bill reference number
- vendor_name: supplier / seller company name
- vendor_tax_id: GST number (GSTIN) or PAN
- invoice_date and due_date: ISO format YYYY-MM-DD
- currency: default "INR" unless clearly stated otherwise
- line_items: array of {description, quantity, unit_price, amount, unit_of_measure}
- total_amount: the final payable amount (including tax)
- Detect duplicates or anomalies and note them in the "notes" field.

Respond ONLY with a JSON object matching this exact schema (no markdown, no explanation):
{{
  "vendor_name": "string",
  "vendor_tax_id": "string or null",
  "invoice_number": "string",
  "invoice_date": "YYYY-MM-DD or null",
  "due_date": "YYYY-MM-DD or null",
  "currency": "INR",
  "subtotal": number or null,
  "tax_amount": number or null,
  "total_amount": number,
  "line_items": [
    {{
      "description": "string",
      "quantity": number,
      "unit_price": number,
      "amount": number,
      "unit_of_measure": "string"
    }}
  ],
  "notes": "string or null"
}}

--- INVOICE TEXT ---
{raw_text}
"""


SALES_ORDER_EXTRACTION_PROMPT = """
You are an expert sales operations analyst. 

Your task: Extract ALL structured order data from the message/document below and return a single valid JSON object.

Rules:
- customer_name: buyer / customer company or person name
- customer_email and customer_phone: extract if present, else null
- order_date and requested_delivery_date: ISO format YYYY-MM-DD, infer today's date if order_date is missing
- delivery_address: full address as a single string
- line_items: array of ordered products/services with quantity and price if available
- urgency: "urgent" if keywords like ASAP, urgent, immediate found; else "normal"
- special_instructions: any delivery notes, packing instructions, etc.

Respond ONLY with a JSON object matching this exact schema (no markdown, no explanation):
{{
  "customer_name": "string",
  "customer_email": "string or null",
  "customer_phone": "string or null",
  "order_date": "YYYY-MM-DD or null",
  "requested_delivery_date": "YYYY-MM-DD or null",
  "delivery_address": "string or null",
  "currency": "INR",
  "line_items": [
    {{
      "item_description": "string",
      "quantity": number,
      "unit_price": number or null,
      "unit_of_measure": "PCS"
    }}
  ],
  "special_instructions": "string or null",
  "urgency": "normal"
}}

--- ORDER TEXT ---
{raw_text}
"""


ANOMALY_CHECK_PROMPT = """
You are an internal audit assistant. Review this extracted invoice data and identify any issues.

Check for:
1. Duplicate invoice number patterns
2. Line item amounts that don't match quantity × unit_price
3. Total that doesn't match sum of line items + tax
4. Missing critical fields (vendor name, invoice number, total)
5. Suspicious round numbers or unusual amounts

Data: {extracted_data}

Respond with a JSON object:
{{
  "has_anomalies": true/false,
  "anomalies": ["list of issues found"],
  "risk_level": "low" | "medium" | "high"
}}
"""
