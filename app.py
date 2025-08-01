import streamlit as st
import pandas as pd
import plotly.express as px
from io import StringIO

st.set_page_config(page_title="📈 Expense Tracker & Analyzer", layout="wide")
st.title("📈 Expense Tracker & Analyzer")

# --- Load or upload data ---
def load_data():
    uploaded_file = st.file_uploader("📤 Upload your expenses CSV", type=["csv"])
    if uploaded_file:
        return pd.read_csv(uploaded_file, parse_dates=["Date"])
    else:
        return pd.DataFrame(columns=["Date", "Category", "Amount", "Description"])

df = load_data()

# --- Add expense manually ---
with st.expander("➕ Add Expense Manually"):
    with st.form("expense_form"):
        col1, col2, col3 = st.columns(3)
        date = col1.date_input("Date")
        category = col2.selectbox("Category", ["Food", "Transport", "Utilities", "Entertainment", "Other"])
        amount = col3.number_input("Amount", min_value=0.0)
        description = st.text_input("Description")
        submitted = st.form_submit_button("Add Expense")
        if submitted:
            new_row = pd.DataFrame({
                "Date": [pd.to_datetime(date)],
                "Category": [category],
                "Amount": [amount],
                "Description": [description]
            })
            df = pd.concat([df, new_row], ignore_index=True)
            st.success("✅ Expense added!")

# --- Filters ---
if not df.empty:
    st.subheader("📊 Filter Your Data")
    col1, col2 = st.columns(2)
    start_date = col1.date_input("Start Date", df["Date"].min())
    end_date = col2.date_input("End Date", df["Date"].max())
    categories = st.multiselect("Category", df["Category"].unique(), default=list(df["Category"].unique()))

    filtered_df = df[
        (df["Date"] >= pd.to_datetime(start_date)) &
        (df["Date"] <= pd.to_datetime(end_date)) &
        (df["Category"].isin(categories))
    ]

    st.dataframe(filtered_df.sort_values("Date"), use_container_width=True)

    # --- Charts ---
    st.subheader("📈 Expense Summary")

    col1, col2 = st.columns(2)
    with col1:
        pie_fig = px.pie(filtered_df, names="Category", values="Amount", title="Expenses by Category")
        st.plotly_chart(pie_fig, use_container_width=True)
    with col2:
        bar_fig = px.bar(filtered_df.groupby("Date").sum(numeric_only=True).reset_index(),
                         x="Date", y="Amount", title="Daily Expenses")
        st.plotly_chart(bar_fig, use_container_width=True)

    # --- Download report ---
    st.download_button("📥 Download Report as CSV", filtered_df.to_csv(index=False), "filtered_expenses.csv", "text/csv")
else:
    st.info("📂 Please upload an expenses CSV file or add entries manually to begin.")

