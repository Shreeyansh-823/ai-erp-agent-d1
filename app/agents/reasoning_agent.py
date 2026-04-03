import json
import logging
from typing import Any
import anthropic

from app.core.config import get_settings
from app.agents.prompt_templates import (
    INVOICE_EXTRACTION_PROMPT,
    SALES_ORDER_EXTRACTION_PROMPT,
    ANOMALY_CHECK_PROMPT,
)
from app.models.invoice_schema import ExtractedInvoice
from app.models.sales_order_schema import ExtractedSalesOrder

logger = logging.getLogger(__name__)


def _get_client() -> anthropic.Anthropic:
    settings = get_settings()
    if not settings.anthropic_configured:
        raise RuntimeError(
            "ANTHROPIC_API_KEY is not set. Add it to your .env file."
        )
    return anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)


def _call_llm(prompt: str, raw_text: str, content_type: str = "text") -> dict:
    """
    Call Claude. Handles plain text AND base64 images/PDFs.
    """
    client = _get_client()

    # ── Image input ─────────────────────────────────────────────────────────
    if raw_text.startswith("__IMAGE_BASE64__:"):
        _, b64data, media_type = raw_text.split(":", 2)
        message_content = [
            {
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": media_type,
                    "data": b64data,
                },
            },
            {"type": "text", "text": prompt.replace("{raw_text}", "[See image above]")},
        ]
    # ── Scanned PDF (send as document) ──────────────────────────────────────
    elif raw_text.startswith("__SCANNED_PDF__:"):
        b64data = raw_text.split(":", 1)[1]
        message_content = [
            {
                "type": "document",
                "source": {
                    "type": "base64",
                    "media_type": "application/pdf",
                    "data": b64data,
                },
            },
            {"type": "text", "text": prompt.replace("{raw_text}", "[See document above]")},
        ]
    # ── Plain text ───────────────────────────────────────────────────────────
    else:
        message_content = prompt.format(raw_text=raw_text[:12000])

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": message_content}],
    )

    raw_response = response.content[0].text.strip()

    # Strip markdown code fences if present
    if raw_response.startswith("```"):
        raw_response = raw_response.split("```")[1]
        if raw_response.startswith("json"):
            raw_response = raw_response[4:]

    return json.loads(raw_response)


async def extract_invoice(raw_text: str) -> ExtractedInvoice:
    data = _call_llm(INVOICE_EXTRACTION_PROMPT, raw_text)
    data["raw_text_preview"] = raw_text[:300] if not raw_text.startswith("__") else "[binary file]"
    return ExtractedInvoice(**data)


async def extract_sales_order(raw_text: str) -> ExtractedSalesOrder:
    data = _call_llm(SALES_ORDER_EXTRACTION_PROMPT, raw_text)
    data["raw_text_preview"] = raw_text[:300] if not raw_text.startswith("__") else "[binary file]"
    return ExtractedSalesOrder(**data)


async def check_anomalies(extracted_data: dict) -> dict:
    try:
        return _call_llm(
            ANOMALY_CHECK_PROMPT.replace("{extracted_data}", json.dumps(extracted_data)),
            "",
        )
    except Exception as e:
        logger.warning("Anomaly check failed: %s", e)
        return {"has_anomalies": False, "anomalies": [], "risk_level": "low"}
