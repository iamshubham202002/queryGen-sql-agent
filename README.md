# QueryGen SQL Agent

A Streamlit dashboard that converts natural-language questions into safe SQL queries using Google Gemini and executes them against SQLite or PostgreSQL.

## Project properties

- **Frontend and dashboard:** Streamlit
- **LLM:** Google Gemini
- **Database access:** SQLAlchemy
- **Databases:** SQLite demo database and optional PostgreSQL
- **Data processing:** pandas
- **Visualization:** Plotly
- **Primary use case:** Query invoice and procurement-risk data in plain English
- **Core workflow:** Natural-language question → Gemini SQL generation → read-only validation → database execution → table and chart

## Features

- Natural-language to SQL generation
- SQL preview and manual edit mode
- Read-only SQL execution safeguards
- SQLite demo database and optional PostgreSQL connection
- Interactive result tables and charts
- Example procurement-risk questions
- Database schema display
- Recent-query history
- Gemini API integration

## Architecture

```mermaid
flowchart LR
    U[User question] --> S[Streamlit dashboard]
    S --> A[Query agent]
    A --> G[Gemini API]
    G -->|Generated SQL and explanation| A
    D[(SQLite or PostgreSQL)] --> A
    A --> V[Read-only SQL validation]
    V -->|Validated query| D
    D --> R[Query results]
    R --> S
    S --> O[Table and Plotly chart]
```

## Demo database

The demo database contains the `invoices` table:

| Column | Type | Purpose |
|---|---|---|
| `invoice_id` | TEXT | Unique invoice identifier |
| `vendor` | TEXT | Vendor name |
| `amount` | REAL | Invoice amount |
| `approval_status` | TEXT | Approved, Pending, or Rejected |
| `purchase_order` | TEXT | Purchase-order reference |
| `invoice_date` | TEXT | Invoice date |

The data is synthetic and intended for demonstration only.

## Quick start

```bash
git clone https://github.com/iamshubham202002/queryGen-sql-agent.git
cd queryGen-sql-agent

python -m venv .venv
```

Activate the virtual environment:

```bash
# macOS/Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install and initialize the project:

```bash
pip install -r requirements.txt
python scripts/create_demo_db.py
cp .env.example .env
```

Add your Gemini API key to `.env`:

```env
GOOGLE_API_KEY=your_google_api_key_here
DATABASE_URL=sqlite:///./demo.db
GEMINI_MODEL=gemini-2.0-flash
```

Run the dashboard:

```bash
streamlit run app.py
```

Open the URL printed by Streamlit, usually `http://localhost:8501`.

## Example questions

- Show the top five vendors by total invoice amount
- List pending invoices above 5000
- Find duplicate invoices with the same vendor, amount, and invoice date
- Show monthly invoice totals
- List invoices missing a purchase order

## Example output

Example question:

```text
List pending invoices above 5000
```

The dashboard displays the generated SQL:

```sql
SELECT invoice_id, vendor, amount, approval_status, purchase_order, invoice_date
FROM invoices
WHERE approval_status = 'Pending' AND amount > 5000;
```

It then displays an explanation and a results table similar to:

| invoice_id | vendor | amount | approval_status | purchase_order | invoice_date |
|---|---|---:|---|---|---|
| INV-1003 | City Office Goods | 9800.00 | Pending | NULL | 2026-01-08 |
| INV-1006 | Northwind Supplies | 6100.00 | Pending | NULL | 2026-02-02 |

The dashboard may also show a Plotly bar chart. This is an expected result from the seeded demo data, not a deployed live-output screenshot.

## Data safety

- SQL is checked for `SELECT`, `WITH`, and `EXPLAIN` usage.
- Multiple SQL statements are rejected.
- SQL keywords that may modify data or schema are blocked.
- SQL is editable before execution so that a user can review it.
- For PostgreSQL, use a database role with read-only permissions.
- Never connect this demo to production or confidential data.

These checks reduce risk but do not replace database permissions or manual review.

## Environment variables

| Variable | Purpose |
|---|---|
| `GOOGLE_API_KEY` | Gemini API key |
| `DATABASE_URL` | Optional SQLAlchemy URL; defaults to `sqlite:///./demo.db` |
| `GEMINI_MODEL` | Optional Gemini model; defaults to `gemini-2.0-flash` |

Example PostgreSQL URL:

```text
DATABASE_URL=postgresql://readonly_user:password@localhost:5432/riskdb
```

Do not commit `.env` or database credentials.
