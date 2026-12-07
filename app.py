import altair as alt
import calendar
import datetime
import io
import re
import speech_recognition as sr
import streamlit as st
from streamlit_local_storage import LocalStorage
from translations import CATEGORIES, CATEGORY_KEYWORDS, LANGUAGES, UI

st.set_page_config(page_title="Quick Expense Log", page_icon="💸", layout="wide")

st.markdown(
    """
    <style>
    .block-container { padding-top: 1.5rem; max-width: 1080px; }
    .hero-banner {
        background: linear-gradient(135deg, #10B981 0%, #3B82F6 100%);
        padding: 1.4rem 1.8rem; border-radius: 16px; color: white; margin-bottom: 1.2rem;
    }
    .hero-banner h1 { margin: 0; font-size: 2rem; }
    .hero-banner p { margin: 0.3rem 0 0; opacity: 0.92; }
    div[data-testid="stMetric"] {
        background: rgba(128, 128, 128, 0.08);
        border: 1px solid rgba(128, 128, 128, 0.2);
        padding: 1rem; border-radius: 12px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

EXTRA_UI = {
    "es": {
        "title": "💸 Registro Rápido de Gastos", "subtitle": "Seguimiento diario en 1 toque, voz multilingüe y guardado automático.",
        "settings": "⚙️ Configuración", "currency": "Moneda", "budget": "Presupuesto Mensual", "demo": "✨ Cargar Datos Demo",
        "tab1": "➕ Agregar y Resumen", "tab2": "📊 Análisis y Simulador", "tab3": "🧾 Editar y Exportar",
        "quick_add": "⚡ Agregar en 1 Toque", "new_exp": "Nuevo Gasto", "voice": "🎙️ Voz a Texto (ej. 'Leche 60')",
        "cat": "Categoría", "date": "Fecha", "item": "¿Qué compraste?", "amount": "Monto", "add_btn": "Agregar Gasto",
        "snapshot": "Resumen de Presupuesto", "spent": "Total Gastado", "remain": "Restante", "safe_day": "Seguro / Día", "recent": "Entradas Recientes",
    },
    "fr": {
        "title": "💸 Journal de Dépenses Rapide", "subtitle": "Suivi quotidien en 1 clic, saisie vocale et sauvegarde auto.",
        "settings": "⚙️ Paramètres", "currency": "Devise", "budget": "Budget Mensuel", "demo": "✨ Charger Données Démo",
        "tab1": "➕ Ajouter et Aperçu", "tab2": "📊 Analyses et Simulateur", "tab3": "🧾 Modifier et Exporter",
        "quick_add": "⚡ Ajout en 1 Clic", "new_exp": "Nouvelle Dépense", "voice": "🎙️ Voix en Texte (ex. 'Lait 60')",
        "cat": "Catégorie", "date": "Date", "item": "Qu'avez-vous acheté ?", "amount": "Montant", "add_btn": "Ajouter Dépense",
        "snapshot": "Aperçu du Budget", "spent": "Total Dépensé", "remain": "Restant", "safe_day": "Sûr / Jour", "recent": "Entrées Récentes",
    },
    "ja": {
        "title": "💸 クイック支出ログ", "subtitle": "1タップ記録、多言語音声入力、自動保存に対応。",
        "settings": "⚙️ 設定", "currency": "通貨", "budget": "月間予算", "demo": "✨ デモデータを読み込む",
        "tab1": "➕ 追加と概要", "tab2": "📊 分析とシミュレーター", "tab3": "🧾 編集と出力",
        "quick_add": "⚡ 1タップ追加", "new_exp": "新しい支出", "voice": "🎙️ 音声入力（例: '牛乳 60'）",
        "cat": "カテゴリー", "date": "日付", "item": "何を買いましたか？", "amount": "金額", "add_btn": "支出を追加",
        "snapshot": "予算スナップショット", "spent": "合計支出", "remain": "残高", "safe_day": "1日の目安", "recent": "最近の記録",
    },
    "de": {
        "title": "💸 Schnelles Ausgabenbuch", "subtitle": "1-Tap-Tracking, Spracheingabe und automatisches Speichern.",
        "settings": "⚙️ Einstellungen", "currency": "Währung", "budget": "Monatsbudget", "demo": "✨ Demodaten laden",
        "tab1": "➕ Hinzufügen", "tab2": "📊 Analyse & Simulator", "tab3": "🧾 Bearbeiten & Export",
        "quick_add": "⚡ 1-Tap Schnell", "new_exp": "Neue Ausgabe", "voice": "🎙️ Sprache zu Text (z.B. 'Milch 60')",
        "cat": "Kategorie", "date": "Datum", "item": "Was hast du gekauft?", "amount": "Betrag", "add_btn": "Hinzufügen",
        "snapshot": "Budget-Übersicht", "spent": "Ausgegeben", "remain": "Verbleibend", "safe_day": "Sicher / Tag", "recent": "Letzte Einträge",
    },
    "ar": {
        "title": "💸 سجل المصروفات السريع", "subtitle": "تتبع يومي بضغطة واحدة، إدخال صوتي وحفظ تلقائي.",
        "settings": "⚙️ الإعدادات", "currency": "العملة", "budget": "الميزانية الشهرية", "demo": "✨ تحميل بيانات تجريبية",
        "tab1": "➕ إضافة ونظرة عامة", "tab2": "📊 التحليلات", "tab3": "🧾 تعديل وتصدير",
        "quick_add": "⚡ إضافة سريعة", "new_exp": "مصروف جديد", "voice": "🎙️ صوت إلى نص",
        "cat": "الفئة", "date": "التاريخ", "item": "ماذا اشتريت؟", "amount": "المبلغ", "add_btn": "إضافة مصروف",
        "snapshot": "ملخص الميزانية", "spent": "إجمالي الإنفاق", "remain": "المتبقي", "safe_day": "المتاح يومياً", "recent": "أحدث المصروفات",
    },
    "zh-CN": {
        "title": "💸 快速记账本", "subtitle": "一键记账、多语言语音输入、自动保存。",
        "settings": "⚙️ 设置", "currency": "货币", "budget": "每月预算", "demo": "✨ 加载示例数据",
        "tab1": "➕ 添加与概览", "tab2": "📊 分析与模拟", "tab3": "🧾 编辑与导出",
        "quick_add": "⚡ 一键快记", "new_exp": "新支出", "voice": "🎙️ 语音输入（如 '牛奶 60'）",
        "cat": "分类", "date": "日期", "item": "买了什么？", "amount": "金额", "add_btn": "添加支出",
        "snapshot": "预算概览", "spent": "总支出", "remain": "剩余预算", "safe_day": "每日可用", "recent": "最近记录",
    },
}


def get_ui_text(target_lang):
    if target_lang in UI:
        return UI[target_lang]
    return EXTRA_UI.get(target_lang, UI["en"])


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
    return cleaned, amount, detect_category(spoken)


def reply_to_user(prompt, expenses, budget, currency):
    q = prompt.lower()
    if not expenses:
        return "You haven't logged any expenses yet! Add one in Tab 1 or click **✨ Load Demo Data** in the sidebar."

    total = sum(float(e.get("Amount") or 0) for e in expenses)
    remaining = budget - total

    for cat in CATEGORIES:
        cat_word = cat.split(" ", 1)[1].lower()
        if cat_word in q:
            cat_sum = sum(float(e.get("Amount") or 0) for e in expenses if e["Category"] == cat)
            return f"You've spent **{currency}{cat_sum:,.2f}** on **{cat}** so far."

    if any(w in q for w in ["biggest", "highest", "most", "top"]):
        biggest = max(expenses, key=lambda e: float(e.get("Amount") or 0))
        return f"Your biggest single expense is **{biggest['Item']}** ({currency}{float(biggest.get('Amount') or 0):,.2f}) under {biggest['Category']}."
    if any(w in q for w in ["save", "tip", "advice", "reduce"]):
        totals = {}
        for e in expenses:
            totals[e["Category"]] = totals.get(e["Category"], 0) + float(e.get("Amount") or 0)
        top_cat = max(totals, key=totals.get)
        return f"Your highest spending is in **{top_cat}** ({currency}{totals[top_cat]:,.2f}). Cutting it by 20% saves **{currency}{totals[top_cat] * 0.2:,.2f}/month**!"
    if any(w in q for w in ["total", "spent", "how much", "budget", "remain", "left"]):
        return f"You've spent **{currency}{total:,.2f}** out of **{currency}{budget:,.2f}**. Remaining budget: **{currency}{remaining:,.2f}**."

    return "Ask me things like: *'How much did I spend?'*, *'What
