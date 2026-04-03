from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
import os

from app.api.endpoints.invoices import router as invoice_router
from app.api.endpoints.sales_orders import router as sales_router
from app.core.config import get_settings

settings = get_settings()

app = FastAPI(
    title="AI ERP Agent — Business Central",
    description=(
        "AI-powered invoice & sales order automation for Microsoft Business Central. "
        "Claude reads documents, extracts structured data, validates it, "
        "and posts records to BC."
    ),
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(invoice_router, prefix="/api/v1")
app.include_router(sales_router, prefix="/api/v1")

# Serve frontend
frontend_dir = os.path.join(os.path.dirname(__file__), "..", "frontend")
if os.path.exists(frontend_dir):
    app.mount("/static", StaticFiles(directory=frontend_dir), name="static")

    @app.get("/")
    async def serve_frontend():
        return FileResponse(os.path.join(frontend_dir, "index.html"))


@app.get("/api/v1/health")
async def health():
    return {
        "status": "ok",
        "anthropic_configured": settings.anthropic_configured,
        "bc_configured": settings.bc_configured,
        "mode": "live" if settings.bc_configured else "demo",
    }
