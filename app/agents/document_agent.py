import io
import base64
import logging
from typing import Optional

logger = logging.getLogger(__name__)


async def extract_text_from_file(
    file_bytes: bytes,
    filename: str,
    content_type: str,
) -> str:
    """
    Extract raw text from uploaded file.
    Supports: PDF, plain text, images (via Claude vision).
    Falls back gracefully when libraries are unavailable.
    """
    fname = filename.lower()

    # ── Plain text ──────────────────────────────────────────────────────────
    if content_type.startswith("text/") or fname.endswith(".txt"):
        return file_bytes.decode("utf-8", errors="replace")

    # ── PDF ─────────────────────────────────────────────────────────────────
    if content_type == "application/pdf" or fname.endswith(".pdf"):
        return _extract_pdf_text(file_bytes)

    # ── Image — return base64 so Claude vision can read it ──────────────────
    if content_type.startswith("image/") or fname.endswith(
        (".png", ".jpg", ".jpeg", ".webp", ".gif")
    ):
        return f"__IMAGE_BASE64__:{base64.b64encode(file_bytes).decode()}:{content_type}"

    # Fallback: try UTF-8 decode
    return file_bytes.decode("utf-8", errors="replace")


def _extract_pdf_text(file_bytes: bytes) -> str:
    try:
        import PyPDF2  # type: ignore

        reader = PyPDF2.PdfReader(io.BytesIO(file_bytes))
        pages = []
        for page in reader.pages:
            text = page.extract_text() or ""
            pages.append(text)
        combined = "\n".join(pages).strip()
        if combined:
            return combined
    except Exception as e:
        logger.warning("PyPDF2 extraction failed: %s", e)

    # If text extraction yields nothing (scanned PDF), return marker
    return "__SCANNED_PDF__:" + base64.b64encode(file_bytes).decode()
