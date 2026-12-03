import csv
import datetime
import io
import re
import speech_recognition as sr
import streamlit as st

st.set_page_config(page_title="Quick Expense Log", page_icon="💸", layout="wide")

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

CATEGORIES = [
    "🍔 Food",
    "🛒 Groceries",
    "🚌 Travel",
    "🛍️ Shopping",
    "💡 Bills",
    "🏥 Health",
    "📚 Education",
    "🎬 Entertainment",
    "📦 Other",
]

if "expenses" not in st.session_state:
    st.session_state.expenses = []
if "last_uploaded" not in st.session_state:
    st.session_state.last_uploaded = None
if "last_audio" not in st.session_state:
    st.session_state.last_audio = None
if "voice_item" not in st.session_state:
    st.session_state.voice_item = ""
if "voice_amount" not in st.session_state:
    st.session_state.voice_amount = 0.0

# Sidebar: Currency, Budget, Demo Data & CSV reload
with st.sidebar:
    st.header("⚙️ Settings")
    currency = st.selectbox("Currency", ["₹", "$", "€", "£"], index=0)
    budget = st.number_input("Monthly Budget", min_value=0.0, value=2000.0, step=100.0)
    st.divider()

    if st.button("✨ Load Demo Data", use_container_width=True):
        today = datetime.date.today()
        st.session_state.expenses = [
            {"Date": str(today - datetime.timedelta(days=3)), "Item": "Vegetables & Milk", "Category": "🛒 Groceries", "Amount": 240.0},
            {"Date": str(today - datetime.timedelta(days=2)), "Item": "Auto Rickshaw", "Category": "🚌 Travel", "Amount": 80.0},
            {"Date": str(today - datetime.timedelta(days=2)), "Item": "Python Book", "Category": "📚 Education", "Amount": 350.0},
            {"Date": str(today - datetime.timedelta(days=1)), "Item": "Phone Recharge", "Category": "💡 Bills", "Amount": 299.0},
            {"Date": str(today), "Item": "Cold Coffee", "Category": "🍔 Food", "Amount": 95.0},
        ]
        st.toast("Demo expenses loaded!")

    uploaded_file = st.file_uploader("📂 Reload saved CSV", type=["csv"])
    if uploaded_file is not None:
        file_key = (uploaded_file.name, uploaded_file.size)
        if file_key != st.session_state.last_uploaded:
            text = uploaded_file.getvalue().decode("utf-8")
            reader = csv.DictReader(io.StringIO(text))
            for row in reader:
                st.session_state.expenses.append({
                    "Date": row.get("Date", str(datetime.date.today())),
                    "Item": row["Item"],
                    "Category": row["Category"],
                    "Amount": float(row["Amount"]),
                })
            st.session_state.last_uploaded = file_key
            st.success("Loaded saved expenses!")

st.title("💸 Quick Expense Log")
st.caption("Track daily spending, use voice-to-text, explore insights, and simulate savings.")

tab1, tab2, tab3 = st.tabs(["➕ Add & Overview", "📊 Analytics & Simulator", "🧾 Edit & Export"])

with tab1:
    left, right = st.columns([1, 1.4], gap="large")

    with left:
        st.subheader("New Expense")

        # Voice-to-Text input (fills Item and Amount automatically)
        audio = st.audio_input("🎙️ Voice-to-Text (say e.g. 'Milk 60')")
        if audio is not None:
            audio_key = (audio.name, audio.size)
            if audio_key != st.session_state.last_audio:
                st.session_state.last_audio = audio_key
                r = sr.Recognizer()
                try:
                    with sr.AudioFile(io.BytesIO(audio.getvalue())) as source:
                        audio_data = r.record(source)
                    spoken = r.recognize_google(audio_data)
                    st.success(f"Heard: **{spoken}**")

                    num_match = re.search(r"\d+(\.\d+)?", spoken)
                    if num_match:
                        st.session_state.voice_amount = float(num_match.group())
                        st.session_state.voice_item = spoken.replace(num_match.group(), "").strip(" ,.-")
                    else:
                        st.session_state.voice_item = spoken
                except sr.UnknownValueError:
                    st.warning("Couldn't understand the audio—please try speaking clearly.")
                except sr.RequestError:
                    st.error("Speech service is temporarily unavailable.")

        with st.form("add_expense", clear_on_submit=True):
            expense_date = st.date_input("Date", datetime.date.today())
            item = st.text_input("What did you buy?", value=st.session_state.voice_item, placeholder="e.g., Coffee, Milk, Bus ticket")
            category = st.selectbox("Category", CATEGORIES)
            amount = st.number_input(f"Amount ({currency})", min_value=0.0, value=st.session_state.voice_amount, step=10.0)
            submitted = st.form_submit_button("Add Expense", use_container_width=True, type="primary")

            if submitted and item:
                st.session_state.expenses.append({
                    "Date": str(expense_date),
                    "Item": item,
                    "Category": category,
                    "Amount": amount,
                })
                st.session_state.voice_item = ""
                st.session_state.voice_amount = 0.0
                st.toast(f"Added {item} ({currency}{amount:.2f})")

    with right:
        st.subheader("Budget Snapshot")
        amounts = [float(e.get("Amount") or 0) for e in st.session_state.expenses]
        total = sum(amounts)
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
            avg = total / len(amounts)
            biggest = max(st.session_state.expenses, key=lambda e: float(e.get("Amount") or 0))
            big_amt = float(biggest.get("Amount") or 0)
            st.info(f"💡 **Smart Insight:** Average spend is **{currency}{avg:,.2f}**. Biggest expense: **{biggest['Item']}** ({currency}{big_amt:,.2f}).")

            st.write("**Recent Entries**")
            st.dataframe(st.session_state.expenses[-5:][::-1], use_container_width=True, hide_index=True)
        else:
            st.info("Add an expense on the left, or click **✨ Load Demo Data** in the sidebar to test!")

with tab2:
    if not st.session_state.expenses:
        st.info("Add expenses (or load Demo Data from the sidebar) to unlock charts and the savings simulator.")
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
            top_amt = category_totals[top_cat]

            st.subheader("🎯 What-If Savings Simulator")
            cut_pct = st.slider(f"What if you reduce **{top_cat}** spending by:", 5, 50, 20, step=5, format="%d%%")
            monthly_save = top_amt * (cut_pct / 100)
            yearly_save = monthly_save * 12

            s1, s2 = st.columns(2)
            s1.metric("Monthly Savings", f"{currency}{monthly_save:,.2f}")
            s2.metric("Yearly Savings", f"{currency}{yearly_save:,.2f}")

with tab3:
    if not st.session_state.expenses:
        st.info("No expenses to edit or export yet.")
    else:
        search = st.text_input("🔍 Search expenses", placeholder="Type a date (2026-12-03), item, or category...")
        if search:
            matches = [
                e for e in st.session_state.expenses
                if search.lower() in e.get("Date", "").lower()
                or search.lower() in e["Item"].lower()
                or search.lower() in e["Category"].lower()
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

        csv_lines = ["Date,Item,Category,Amount"]
        for e in st.session_state.expenses:
            amt = float(e.get("Amount") or 0)
            csv_lines.append(f"{e.get('Date', '')},{e.get('Item', '')},{e.get('Category', '')},{amt:.2f}")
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
