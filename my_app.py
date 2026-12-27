import json
import streamlit as st
import pandas as pd
from google import genai

st.title("AI Data Analyst")
st.write("My First Project")

file = st.file_uploader("Upload your CSV file", type="csv")

if file:
    df = pd.read_csv(file)

    st.subheader("Data Cleaning")
    st.write("Missing values:", int(df.isna().sum().sum()))
    st.write("Duplicate rows:", int(df.duplicated().sum()))
    df = df.drop_duplicates().dropna()

    st.write("Rows after cleaning:", df.shape[0])
    st.write("Columns:", df.shape[1])
    st.dataframe(df)

    st.subheader("Chart")
    group = st.selectbox("Group by", df.select_dtypes(exclude="number").columns)
    value = st.selectbox("Value", df.select_dtypes(include="number").columns)
    result = df.groupby(group)[value].sum()
    st.bar_chart(result)
    st.write("Highest:", result.idxmax(), "-", result.max())

    st.subheader("Ask AI")
    key = st.text_input("Gemini API key", type="password")
    question = st.text_input("Ask a question", placeholder="Total sales by city")

    if st.button("Ask") and key and question:
        prompt = f"""Columns: {list(df.columns)}
Question: {question}
Return only JSON with keys group, value (column names) and agg (sum, mean or max)."""
        try:
            client = genai.Client(api_key=key)
            response = client.models.generate_content(
                model="gemini-3.5-flash",
                contents=prompt,
                config={"response_mime_type": "application/json"},
            )
            plan = json.loads(response.text)
            if plan["agg"] in ["sum", "mean", "max"]:
                answer = df.groupby(plan["group"])[plan["value"]].agg(plan["agg"])
                st.write(answer)
                st.bar_chart(answer)
            else:
                st.warning("Try another question.")
        except Exception as e:
            st.error(f"Error: {e}")