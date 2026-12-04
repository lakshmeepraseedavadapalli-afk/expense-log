import calendar
import datetime
import io
import re
import speech_recognition as sr
import streamlit as st
from streamlit_local_storage import LocalStorage

st.set_page_config(page_title="Quick Expense Log", page_icon="💸", layout="wide")

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; max-width: 1080px; }
    .hero-banner {
        background: linear-gradient(135deg, #10B981 0%, #3B82F6 100%);
        padding: 1.4rem 1.8rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 1.2rem;
    }
    .hero-banner h1 { margin: 0; font-size: 2rem; }
    .hero-banner p { margin: 0.3rem 0 0; opacity: 0.92; }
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

CATEGORY_KEYWORDS = {
    "🛒 Groceries": ["milk", "grocery", "groceries", "vegetables", "veggies", "fruits", "bread", "eggs", "rice", "curd", "oil", "sugar"],
    "🚌 Travel": ["auto", "bus", "cab", "uber", "ola", "rapido", "train", "metro", "petrol", "fuel", "ticket", "travel"],
    "💡 Bills": ["recharge", "bill", "electricity", "wifi", "internet", "rent", "water", "gas", "mobile"],
    "🏥 Health": ["medicine", "tablet", "doctor", "hospital", "pharmacy", "clinic", "health"],
    "📚 Education": ["book", "books", "notebook", "pen", "course", "exam", "college", "tuition", "xerox"],
    "🎬 Entertainment": ["movie", "cinema", "game", "netflix", "spotify", "concert", "outing"],
    "🛍️ Shopping": ["shirt", "shoes", "clothes", "dress", "bag", "amazon", "flipkart", "shopping", "gift"],
    "🍔 Food": ["chai", "tea", "coffee", "dosa", "idli", "biryani", "lunch", "dinner", "breakfast", "snacks", "pizza", "burger", "food"],
}


def detect_category(text):
    lower = text.lower()
    for cat, words in CATEGORY_KEYWORDS.items():
        if any(w in lower for w in words):
            return cat
    return "📦 Other"


def parse_voice_expense(spoken):
    num_match = re.search(r"\d+(?:\.\d+)?", spoken)
    amount = float(num_match.group()) if num_match else 0.0
    cleaned = spoken.replace(num_match.group(), "") if num_match else spoken
    cleaned = re.sub(r"\b(paid|spent|bought|for|on|at|rupees|rupee|rs|inr)\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = " ".join(cleaned.split()).strip(" ,.-").capitalize()
    cat = detect_category(spoken)
    return cleaned, amount, CATEGORIES.index(cat)


localS = LocalStorage()

if "expenses" not in st.session_state:
    st.session_state.expenses = []
if "ls_loaded" not in st.session_state:
    st.session_state.ls_loaded = False
if "last_audio" not in st.session_state:
    st.session_state.last_audio = None
if "voice_item" not in st.session_state:
    st.session_state.voice_item = ""
if "voice_amount" not in st.session_state:
    st.session_state.voice_amount = 0.0
if "voice_cat_index" not in st.session_state:
    st.session_state.voice_cat_index = 0
if "voice_heard" not in st.session_state:
    st.session_state.voice_heard = ""

if not st.session_state.ls_loaded:
    saved_data = localS.getItem("quick_expense_log")
    if isinstance(saved_data, list):
        st.session_state.expenses = saved_data
        st.session_state.ls_loaded = True


def save_expenses():
    localS.setItem("quick_expense_log", st.session_state.expenses)
    st.session_state.ls_loaded = True


# Sidebar: Currency, Budget & Demo Data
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
            {"Date": str(today - datetime.timedelta(days=2)), "Item": "Movie Night (1/3 split)", "Category": "🎬 Entertainment", "Amount": 180.0},
            {"Date": str(today - datetime.timedelta(days=1)), "Item": "Phone Recharge", "Category": "💡 Bills", "Amount": 299.0},
            {"Date": str(today), "Item": "Cold Coffee", "Category": "🍔 Food", "Amount": 95.0},
        ]
        save_expenses()
        st.toast("Demo expenses loaded & saved!")

    st.caption("💾 Your expenses auto-save in your browser.")

st.markdown(
    """
    <div class="hero-banner">
        <h1>💸 Quick Expense Log</h1>
        <p>1-tap daily tracking, smart voice entry, friend bill splitting, and automatic browser save.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

tab1, tab2, tab3 = st.tabs(["➕ Add & Overview", "📊 Analytics & Simulator", "🧾 Edit & Export"])

with tab1:
    left, right = st.columns([1, 1.4], gap="large")

    with left:
        st.subheader("⚡ 1-Tap Quick Add")
        today_str = str(datetime.date.today())
        q1, q2, q3 = st.columns(3)
        if q1.button("☕ Chai (20)", use_container_width=True):
            st.session_state.expenses.append({"Date": today_str, "Item": "Chai", "Category": "🍔 Food", "Amount": 20.0})
            save_expenses()
            st.toast("Added Chai!")
            st.rerun()
        if q2.button("🍿 Snacks (50)", use_container_width=True):
            st.session_state.expenses.append({"Date": today_str, "Item": "Snacks", "Category": "🍔 Food", "Amount": 50.0})
            save_expenses()
            st.toast("Added Snacks!")
            st.rerun()
        if q3.button("🚌 Auto (40)", use_container_width=True):
            st.session_state.expenses.append({"Date": today_str, "Item": "Auto", "Category": "🚌 Travel", "Amount": 40.0})
            save_expenses()
            st.toast("Added Auto!")
            st.rerun()

        st.subheader("New Expense")
        audio = st.audio_input("🎙️ Voice-to-Text (say e.g. 'Paid 150 for milk')")
        if audio is not None:
            audio_key = (audio.name, audio.size)
            if audio_key != st.session_state.last_audio:
                st.session_state.last_audio = audio_key
                r = sr.Recognizer()
                try:
                    with sr.AudioFile(io.BytesIO(audio.getvalue())) as source:
                        audio_data = r.record(source)
                    spoken = r.recognize_google(audio_data, language="en-IN")
                    item_text, amt_val, cat_idx = parse_voice_expense(spoken)
                    st.session_state.voice_item = item_text
                    st.session_state.voice_amount = amt_val
                    st.session_state.voice_cat_index = cat_idx
                    st.session_state.voice_heard = spoken
                    st.rerun()
                except sr.UnknownValueError:
                    st.warning("Couldn't understand the audio—please try speaking clearly.")
                except sr.RequestError:
                    st.error("Speech service is temporarily unavailable.")

        if st.session_state.voice_heard:
            st.success(f"Heard: **{st.session_state.voice_heard}** → Category & fields filled below!")

        category = st.selectbox("Category", CATEGORIES, index=st.session_state.voice_cat_index)
        custom_category = ""
        if category == "📦 Other":
            custom_category = st.text_input("Type your custom category", placeholder="e.g., Gifts, Gaming")

        with st.form("add_expense", clear_on_submit=True):
            expense_date = st.date_input("Date", datetime.date.today())
            item = st.text_input("What did you buy?", value=st.session_state.voice_item, placeholder="e.g., Coffee, Milk, Bus ticket")
            amount = st.number_input(f"Amount ({currency})", min_value=0.0, value=st.session_state.voice_amount, step=10.0)
            submitted = st.form_submit_button("Add Expense", use_container_width=True, type="primary")

            if submitted and item:
                final_category = f"📦 {custom_category.strip()}" if category == "📦 Other" and custom_category.strip() else category
                st.session_state.expenses.append({
                    "Date": str(expense_date),
                    "Item": item,
                    "Category": final_category,
                    "Amount": amount,
                })
                save_expenses()
                st.session_state.voice_item = ""
                st.session_state.voice_amount = 0.0
                st.session_state.voice_cat_index = 0
                st.session_state.voice_heard = ""
                st.toast(f"Added {item} ({currency}{amount:.2f})")
                st.rerun()

        with st.expander("👥 Split a Bill with Friends"):
            split_name = st.text_input("What did you split?", placeholder="e.g., Pizza night", key="split_name")
            split_total = st.number_input(f"Total Bill ({currency})", min_value=0.0, step=50.0, key="split_total")
            split_people = st.number_input("Split between (people)", min_value=2, value=2, step=1, key="split_people")
            my_share = split_total / split_people
            st.write(f"Each person pays: **{currency}{my_share:,.2f}**")
            if st.button("Log My Share", use_container_width=True) and split_name and split_total > 0:
                st.session_state.expenses.append({
                    "Date": str(datetime.date.today()),
                    "Item": f"{split_name} (1/{split_people} split)",
                    "Category": "🍔 Food",
                    "Amount": round(my_share, 2),
                })
                save_expenses()
                st.toast(f"Logged your share: {currency}{my_share:,.2f}")
                st.rerun()

    with right:
        st.subheader("Budget Snapshot")
        amounts = [float(e.get("Amount") or 0) for e in st.session_state.expenses]
        total = sum(amounts)
        remaining = budget - total

        today = datetime.date.today()
        last_day = calendar.monthrange(today.year, today.month)[1]
        days_left = max(last_day - today.day + 1, 1)
        daily_safe = max(remaining, 0.0) / days_left

        if budget <= 0 or total / budget < 0.4:
            vibe = "💎 Money Master"
        elif total / budget < 0.75:
            vibe = "😎 Chill Spender"
        elif total <= budget:
            vibe = "⚠️ Careful Mode"
        else:
            vibe = "🚨 Broke Mode"

        m1, m2, m3 = st.columns(3)
        m1.metric("Total Spent", f"{currency}{total:,.2f}")
        m2.metric("Remaining", f"{currency}{remaining:,.2f}")
        m3.metric("Safe / Day", f"{currency}{daily_safe:,.0f}")

        st.write(f"**Current Vibe:** {vibe}")

        if budget > 0:
            pct = min(total / budget, 1.0)
            st.progress(pct, text=f"{pct * 100:.0f}% of {currency}{budget:,.0f} budget used ({days_left} days left)")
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
            st.info("Tap a quick button on the left, or click **✨ Load Demo Data** in the sidebar!")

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
        search = st.text_input("🔍 Search expenses", placeholder="Type a date (2026-12-04), item, or category...")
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
                save_expenses()
                st.rerun()

        csv_lines = ["Date,Item,Category,Amount"]
        for e in st.session_state.expenses:
            amt = float(e.get("Amount") or 0)
            csv_lines.append(f"{e.get('Date', '')},{e.get('Item', '')},{e.get('Category', '')},{amt:.2f}")
        csv_data = "\n".join(csv_lines)

        c1, c2 = st.columns(2)
        with c1:
            st.download_button(
                label="⬇️ Export Report (.csv)",
                data=csv_data,
                file_name="expenses.csv",
                mime="text/csv",
                use_container_width=True,
            )
        with c2:
            if st.button("🗑️ Clear All", use_container_width=True):
                st.session_state.expenses = []
                save_expenses()
                st.rerun()
