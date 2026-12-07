import os

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

from query_agent import generate_sql, get_schema, validate_read_only_sql

load_dotenv()

st.set_page_config(
    page_title="QueryGen SQL Agent",
    page_icon="🧮",
    layout="wide",
)

st.title("🧮 QueryGen SQL Agent")
st.caption("Ask questions in plain English. Gemini generates read-only SQL for your database.")

with st.sidebar:
    st.header("Database settings")
    default_url = os.getenv("DATABASE_URL", "sqlite:///./demo.db")
    database_url = st.text_input("SQLAlchemy database URL", value=default_url)

    st.divider()
    st.header("Example questions")
    examples = [
        "Show the top five vendors by total invoice amount",
        "List pending invoices above 5000",
        "Find duplicate invoices with the same vendor, amount, and invoice date",
        "Show monthly invoice totals",
        "List invoices missing a purchase order",
    ]
    for example in examples:
        if st.button(example, use_container_width=True):
            st.session_state.question = example

    st.divider()
    st.markdown("**Safety**: only read-only SQL is accepted. Use a read-only database account for PostgreSQL.")

try:
    engine = create_engine(database_url)
    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
except Exception as exc:
    st.error("Could not connect to the database.")
    st.code(str(exc))
    st.stop()

schema = get_schema(engine)

col1, col2 = st.columns([2, 1])

with col1:
    question = st.text_area(
        "Ask a question",
        value=st.session_state.get("question", ""),
        height=100,
        placeholder="Which vendors have the highest invoice totals?",
    )

with col2:
    st.subheader("Database schema")
    st.code(schema or "No tables found.", language="text")

if st.button("Generate and run", type="primary", use_container_width=True):
    if not question.strip():
        st.warning("Enter a question first.")
        st.stop()

    try:
        with st.spinner("Gemini is generating SQL..."):
            sql, explanation = generate_sql(question, schema)

        st.subheader("Generated SQL")
        edited_sql = st.text_area("Review or edit SQL", value=sql, height=140)

        try:
            safe_sql = validate_read_only_sql(edited_sql)
        except ValueError as exc:
            st.error(str(exc))
            st.stop()

        with st.spinner("Executing query..."):
            with engine.connect() as connection:
                dataframe = pd.read_sql(text(safe_sql), connection)

        st.success(f"Returned {len(dataframe)} row(s)")

        if explanation:
            st.subheader("Explanation")
            st.write(explanation)

        st.subheader("Results")
        st.dataframe(dataframe, use_container_width=True)

        if not dataframe.empty:
            numeric_columns = dataframe.select_dtypes(include="number").columns.tolist()
            if len(numeric_columns) >= 1:
                st.subheader("Visualization")
                if len(dataframe.columns) >= 2:
                    x_column = st.selectbox("X-axis", options=dataframe.columns, index=0)
                    y_column = st.selectbox(
                        "Y-axis",
                        options=numeric_columns,
                        index=0,
                    )
                    figure = px.bar(dataframe, x=x_column, y=y_column)
                    st.plotly_chart(figure, use_container_width=True)

        history = st.session_state.setdefault("history", [])
        history.insert(0, {"question": question, "sql": safe_sql})
        st.session_state.history = history[:10]

    except Exception as exc:
        st.error("The query could not be generated or executed.")
        st.code(str(exc))

if st.session_state.get("history"):
    st.divider()
    st.subheader("Recent queries")
    for item in st.session_state.history:
        with st.expander(item["question"]):
            st.code(item["sql"], language="sql")
