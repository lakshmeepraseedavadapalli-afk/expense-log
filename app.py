import csv
import io
import streamlit as st

st.set_page_config(page_title="Quick Expense Log", page_icon="💸", layout="wide")

# Subtle custom CSS for card-style metrics and clean spacing
st.markdown(
    """
    <style>
    .block-container { padding-top: 2rem; max-width: 1050px; }
    div[data-testid="stMetric"] {
        background: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.2);
        padding: 1rem;
        border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "expenses" not in st.session_state:
    st.session_state.expenses = []
if "last_uploaded" not in st.session_state:
    st.session_state.last_uploaded = None

# Sidebar: Currency, Budget & CSV reload
with st.sidebar:
    st.header("⚙️ Settings")
    currency = st.selectbox("Currency", ["₹", "$", "€", "£"], index=0)
    budget = st.number_input("Monthly Budget", min_value=0.0, value=2000.0, step=100.0)
    st.divider()
    uploaded_file = st.file_uploader("📂 Reload saved CSV", type=["csv"])

    if uploaded_file is not None:
        file_key = (uploaded_file.name, uploaded_file.size)
        if file_key != st.session_state.last_uploaded:
            text = uploaded_file.getvalue().decode("utf-8")
            reader = csv.DictReader(io.StringIO(text))
            for row in reader:
                st.session_state.expenses.append({
                    "Item": row["Item"],
                    "Category": row["Category"],
                    "Amount": float(row["Amount"]),
                })
            st.session_state.last_uploaded = file_key
            st.success("Loaded saved expenses!")

st.title("💸 Quick Expense Log")
st.caption("Track daily spending, filter by category, and stay on budget.")

tab1, tab2, tab3 = st.tabs(["➕ Add & Overview", "📊 Analytics", "🧾 Edit & Export"])

with tab1:
    left, right = st.columns([1, 1.4], gap="large")

    with left:
        st.subheader("New Expense")
        with st.form("add_expense", clear_on_submit=True):
            item = st.text_input("What did you buy?", placeholder="e.g., Coffee, Bus ticket")
            category = st.selectbox("Category", ["🍔 Food", "🚌 Travel", "🛍️ Shopping", "💡 Bills", "📦 Other"])
            amount = st.number_input(f"Amount ({currency})", min_value=0.0, step=10.0)
            submitted = st.form_submit_button("Add Expense", use_container_width=True, type="primary")

            if submitted and item:
                st.session_state.expenses.append({
                    "Item": item,
                    "Category": category,
                    "Amount": amount,
                })
                st.toast(f"Added {item} ({currency}{amount:.2f})")

    with right:
        st.subheader("Budget Snapshot")
        total = sum(float(e.get("Amount") or 0) for e in st.session_state.expenses)
        remaining = budget - total

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Spent", f"{currency}{total:,.2f}")
        m2.metric("Remaining", f"{currency}{remaining:,.2f}")
        m3.metric("Entries", len(st.session_state.expenses))

        if budget > 0:
            pct = min(total / budget, 1.0)
            st.progress(pct, text=f"{pct * 100:.0f}% of {currency}{budget:,.0f} budget used")
            if total > budget:
                st.warning("You've gone over your monthly budget!")

        if st.session_state.expenses:
            st.write("**Recent Entries**")
            st.dataframe(st.session_state.expenses[-5:][::-1], use_container_width=True, hide_index=True)
        else:
            st.info("Add your first expense on the left to see your summary.")

with tab2:
    if not st.session_state.expenses:
        st.info("Add some expenses first to unlock charts and category filtering.")
    else:
        all_cats = sorted({e["Category"] for e in st.session_state.expenses})
        selected_cats = st.multiselect("Filter by Category", all_cats, default=all_cats)
        filtered = [e for e in st.session_state.expenses if e["Category"] in selected_cats]

        category_totals = {}
        for e in filtered:
            cat = e["Category"]
            category_totals[cat] = category_totals.get(cat, 0) + float(e.get("Amount") or 0)

        if category_totals:
            st.subheader("Spending by Category")
            st.bar_chart(category_totals)
            top_cat = max(category_totals, key=category_totals.get)
            st.success(f"Top spending category: **{top_cat}** ({currency}{category_totals[top_cat]:,.2f})")

with tab3:
    if not st.session_state.expenses:
        st.info("No expenses to edit or export yet.")
    else:
        search = st.text_input("🔍 Search expenses", placeholder="Type an item or category...")
        if search:
            matches = [
                e for e in st.session_state.expenses
                if search.lower() in e["Item"].lower() or search.lower() in e["Category"].lower()
            ]
            st.dataframe(matches, use_container_width=True, hide_index=True)
        else:
            st.caption("Double-click any cell to edit it, or select rows and press Delete.")
            edited = st.data_editor(
                st.session_state.expenses,
                num_rows="dynamic",
                use_container_width=True,
            )
            if edited != st.session_state.expenses:
                st.session_state.expenses = edited
                st.rerun()

        csv_lines = ["Item,Category,Amount"]
        for e in st.session_state.expenses:
            amt = float(e.get("Amount") or 0)
            csv_lines.append(f"{e.get('Item', '')},{e.get('Category', '')},{amt:.2f}")
        csv_data = "\n".join(csv_lines)

        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                label="⬇️ Download CSV",
                data=csv_data,
                file_name="expenses.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with c2:
            if st.button("🗑️ Clear All", use_container_width=True):
                st.session_state.expenses = []
                st.rerun()
