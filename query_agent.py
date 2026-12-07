import os
import re

import google.generativeai as genai
from sqlalchemy import text

BLOCKED_KEYWORDS = (
    "insert", "update", "delete", "drop", "alter", "create", "replace",
    "truncate", "grant", "revoke", "attach", "detach", "vacuum",
    "pragma", "call", "execute", "copy",
)


def validate_read_only_sql(sql: str) -> str:
    sql = (sql or "").strip()
    sql = re.sub(r"^```(?:sql)?", "", sql, flags=re.I).strip()
    sql = re.sub(r"```$", "", sql).strip()
    sql = sql.rstrip(";").strip()

    if not sql:
        raise ValueError("Gemini did not generate a SQL query.")
    if ";" in sql:
        raise ValueError("Multiple SQL statements are not allowed.")

    normalized = re.sub(r"\s+", " ", sql).lower()
    if not re.match(r"^(select|with|explain)\b", normalized):
        raise ValueError("Only SELECT, WITH, and EXPLAIN queries are allowed.")

    if re.search(r"\b(" + "|".join(BLOCKED_KEYWORDS) + r")\b", normalized):
        raise ValueError("The query contains a prohibited write or schema operation.")

    return sql


def get_schema(engine) -> str:
    lines = []
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))
        result.fetchone()

        for table_name in engine.dialect.get_table_names(connection):
            columns = engine.dialect.get_columns(connection, table_name)
            column_text = ", ".join(
                f"{column['name']} {column['type']}" for column in columns
            )
            lines.append(f"- {table_name} ({column_text})")

    return "\n".join(lines) if lines else "No tables found."


def generate_sql(question: str, schema: str) -> tuple[str, str]:
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("GOOGLE_API_KEY is not configured.")

    genai.configure(api_key=api_key)
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.0-flash")

    prompt = f"""
You are a senior SQL analyst. Generate exactly one read-only SQL query.

Database schema:
{schema}

Rules:
- Use only SELECT or WITH statements.
- Never modify data or schema.
- Use SQLite-compatible SQL unless the database clearly uses PostgreSQL syntax.
- Limit results to 100 rows unless the question asks for a summary or count.
- Return only SQL inside a fenced code block.
- If the question cannot be answered from the schema, return: SELECT 'Unable to answer: requested data is not in the schema' AS answer;

Question: {question}
"""

    model = genai.GenerativeModel(model_name)
    response = model.generate_content(prompt)
    sql = validate_read_only_sql(response.text)

    explanation_prompt = f"""
Explain this SQL query to a business analyst in no more than three plain-English sentences.
Do not mention that you are an AI.

SQL:
{sql}

Original question:
{question}
"""
    explanation = model.generate_content(explanation_prompt).text.strip()
    return sql, explanation
