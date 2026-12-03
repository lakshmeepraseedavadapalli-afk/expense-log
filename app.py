import streamlit as st

st.title("Quick Expense Log")

# Sidebar budget setting
budget = st.sidebar.number_input("Monthly Budget", min_value=0.0, value=2000.0, step=100.0)

if "expenses" not in st.session_state:
    st.session_state.expenses = []

with st.form("add_expense", clear_on_submit=True):
    item = st.text_input("What did you buy?")
    category = st.selectbox("Category", ["Food", "Travel", "Shopping", "Bills", "Other"])
    amount = st.number_input("How much did it cost?", min_value=0.0, step=1.0)
    submitted = st.form_submit_button("Add Expense")

    if submitted and item:
        st.session_state.expenses.append({
            "Item": item,
            "Category": category,
            "Amount": amount,
        })

if st.session_state.expenses:
    st.subheader("Your Expenses")
    st.table(st.session_state.expenses)

    total = sum(e["Amount"] for e in st.session_state.expenses)
    remaining = budget - total

    m1, m2 = st.columns(2)
    m1.metric("Total Spent", f"{total:.2f}")
    m2.metric("Remaining Budget", f"{remaining:.2f}")

    if budget > 0:
        progress = min(total / budget, 1.0)
        st.progress(progress)
        if total > budget:
            st.warning("You've gone over your budget!")

    # Add up spending for each category
    category_totals = {}
    for e in st.session_state.expenses:
        cat = e["Category"]
        category_totals[cat] = category_totals.get(cat, 0) + e["Amount"]

    st.subheader("Spending by Category")
    st.bar_chart(category_totals)

    # Build CSV text so you can download your log
    csv_lines = ["Item,Category,Amount"]
    for e in st.session_state.expenses:
        csv_lines.append(f"{e['Item']},{e['Category']},{e['Amount']:.2f}")
    csv_data = "\n".join(csv_lines)

    col1, col2 = st.columns(2)
    with col1:
        st.download_button(
            label="Download CSV",
            data=csv_data,
            file_name="expenses.csv",
            mime="text/csv",
        )
    with col2:
        if st.button("Clear All"):
            st.session_state.expenses = []
            st.rerun()
