# AI ERP Agent — Microsoft Business Central

An AI-powered automation system that uses Claude (Anthropic) to read invoices and sales orders, extract structured data, validate it, and post records to Microsoft Business Central via OData API.

---

## Features

- **Invoice Agent** — Upload PDF/image/text invoices → Claude extracts vendor, line items, GST, totals → validates → posts Purchase Invoice to BC
- **Sales Order Agent** — Paste email/WhatsApp orders → Claude extracts customer, items, delivery → posts Sales Order to BC
- **Anomaly Detection** — Auto-flags duplicate invoices, amount mismatches, missing fields
- **Demo Mode** — Works fully without BC credentials (returns mock BC records)
- **Live Mode** — With BC credentials, creates real records via OData API

---

## Quick Start

### 1. Install dependencies

```bash
cd ai-erp-agent
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env`:

```env
# Required for AI extraction
ANTHROPIC_API_KEY=sk-ant-your-key-here

# Optional — leave blank to run in Demo Mode
BC_TENANT_ID=
BC_CLIENT_ID=
BC_CLIENT_SECRET=
BC_ENVIRONMENT=sandbox
BC_COMPANY_ID=
```

Get your Anthropic API key from: https://console.anthropic.com

### 3. Run the server

```bash
uvicorn app.main:app --reload --port 8000
```

Open http://localhost:8000 in your browser.

---

## Business Central Setup (for Live Mode)

1. Go to Azure Portal → App Registrations → New Registration
2. Set **Redirect URI** to `https://localhost`
3. Under **API Permissions** → Add `Dynamics 365 Business Central` → `Financials.ReadWrite.All`
4. Under **Certificates & Secrets** → New Client Secret → copy value
5. In BC Admin Center → Environments → your environment → Microsoft Entra Apps → add your App ID
6. Copy `Tenant ID`, `Client ID`, `Client Secret`, `Company ID` into `.env`

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/invoices/process` | Extract + optionally post invoice to BC |
| POST | `/api/v1/invoices/extract-only` | Extract invoice data only |
| POST | `/api/v1/sales-orders/process` | Extract + optionally post sales order to BC |
| POST | `/api/v1/sales-orders/extract-only` | Extract sales order data only |
| GET | `/api/v1/health` | System health check |
| GET | `/docs` | Swagger UI (interactive API docs) |

---

## Project Structure

```
ai-erp-agent/
├── app/
│   ├── main.py                    # FastAPI entry point
│   ├── api/endpoints/
│   │   ├── invoices.py            # Invoice routes
│   │   └── sales_orders.py        # Sales order routes
│   ├── core/
│   │   ├── config.py              # Settings (env vars)
│   │   └── security.py            # OAuth2 token management
│   ├── agents/
│   │   ├── prompt_templates.py    # System prompts for Claude
│   │   ├── document_agent.py      # PDF/image text extraction
│   │   └── reasoning_agent.py     # Claude API calls
│   ├── services/
│   │   ├── business_central.py    # BC OData API wrappers
│   │   └── storage.py             # File storage
│   ├── models/
│   │   ├── invoice_schema.py      # Invoice Pydantic models
│   │   ├── sales_order_schema.py  # Sales order models
│   │   └── erp_payload.py         # BC result model
│   └── utils/
│       └── validators.py          # Pre-BC validation logic
├── frontend/
│   └── index.html                 # Full dashboard UI
├── .env                           # Your secrets (gitignored)
├── .env.example                   # Template
├── dockerfile
└── requirements.txt
```

---

## Docker

```bash
docker build -t ai-erp-agent .
docker run -p 8000:8000 --env-file .env ai-erp-agent
```

---

## How it Works

```
User uploads invoice PDF
        ↓
document_agent.py → extracts text (PyPDF2 / Claude vision for images)
        ↓
reasoning_agent.py → calls Claude claude-sonnet-4-20250514 with extraction prompt
        ↓
Pydantic models validate + type-check the extracted JSON
        ↓
validators.py checks amounts, required fields, line item math
        ↓
check_anomalies() — Claude reviews for duplicate/fraud signals
        ↓
business_central.py → POST to BC OData API (or returns demo record)
        ↓
JSON response with extracted data + BC record number
```
