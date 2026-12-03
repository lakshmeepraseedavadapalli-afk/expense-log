import streamlit as st

st.title("Quick Expense Log")

if "expenses" not in st.session_state:
    st.session_state.expenses = []

with st.form("add_expense", clear_on_submit=True):
    item = st.text_input("What did you buy?")
    amount = st.number_input("How much did it cost?", min_value=0.0, step=1.0)
    submitted = st.form_submit_button("Add Expense")

    if submitted and item:
        st.session_state.expenses.append({"Item": item, "Amount": amount})

if st.session_state.expenses:
    st.subheader("Your Expenses")
    st.table(st.session_state.expenses)
    total = sum(e["Amount"] for e in st.session_state.expenses)
    st.metric("Total Spent", f"{total:.2f}")
