# QueryGen SQL Agent

A Streamlit dashboard that converts natural-language questions into safe SQL queries using Gemini and executes them against SQLite or PostgreSQL.

## Features

- Natural-language to SQL generation
- SQL preview and manual edit mode
- Read-only SQL execution safeguards
- SQLite demo database and optional PostgreSQL connection
- Interactive result tables and charts
- Example procurement-risk questions
- Schema and query history sidebar
- Gemini API integration

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python scripts/create_demo_db.py
cp .env.example .env
# Add GOOGLE_API_KEY to .env
streamlit run app.py
```

Open the URL printed by Streamlit and try:

- Show the top five vendors by total invoice amount
- List pending invoices above 5000
- Find duplicate invoices with the same vendor, amount, and date
- Show monthly invoice totals

## Architecture

1. Streamlit collects a natural-language question.
2. The app inspects the configured database schema.
3. Gemini receives the question and schema and generates a single read-only SQL query.
4. SQLAlchemy executes the query safely against SQLite or PostgreSQL.
5. Streamlit displays a table, automatic chart, explanation, and generated SQL.

## Data safety

- Only `SELECT`, `WITH`, `PRAGMA table_info`, and `EXPLAIN` statements are allowed.
- Multiple statements are rejected.
- SQL keywords that can modify data or schema are blocked.
- For PostgreSQL, use a database role with read-only permissions.
- Never connect this demo to production or confidential data.

## Environment variables

| Variable | Purpose |
|---|---|
| `GOOGLE_API_KEY` | Gemini API key |
| `DATABASE_URL` | Optional SQLAlchemy URL; defaults to `sqlite:///./demo.db` |
| `GEMINI_MODEL` | Optional model; defaults to `gemini-2.0-flash` |

## Example PostgreSQL URL

```text
DATABASE_URL=postgresql://readonly_user:password@localhost:5432/riskdb
```

Do not commit `.env` or database credentials.
