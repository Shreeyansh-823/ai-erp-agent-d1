"""
Storage service — Azure Blob / SharePoint integration placeholder.
In demo mode, files are kept in memory only.
"""
import io
from typing import Optional


_in_memory_store: dict[str, bytes] = {}


async def save_file(filename: str, data: bytes) -> str:
    """Save file. Returns a URI."""
    _in_memory_store[filename] = data
    return f"memory://{filename}"


async def get_file(filename: str) -> Optional[bytes]:
    return _in_memory_store.get(filename)
