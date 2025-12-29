import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from difflib import get_close_matches
import numpy as np

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------
st.set_page_config(
    page_title="📊 Nutrition Monitoring Dashboard",
    page_icon="🥗",
    layout="wide"
)

# --------------------------------------------------
# THEME (PASTEL GREEN)
# --------------------------------------------------
st.markdown("""
<style>
/* =========================
   GLOBAL – QUIET LUXURY
========================= */
.stApp {
    background: linear-gradient(180deg, #050505 0%, #0B0B0B 100%);
    color: #EDEAE4 !important; /* ivory white */
    font-family: "Helvetica Neue", "Didot", "Playfair Display", serif;
    letter-spacing: 0.3px;
}

/* =========================
   SIDEBAR – MATTE BLACK
========================= */
[data-testid="stSidebar"] {
    background: #020202 !important;
    border-right: 1px solid #1C1C1C;
}
[data-testid="stSidebar"] * {
    color: #EDEAE4 !important;
}

/* =========================
   HEADERS – EDITORIAL
========================= */
h1 {
    font-size: 2.7rem !important;
    font-weight: 600;
    color: #FFFFFF !important;
    letter-spacing: 1px;
}
h2 {
    font-weight: 500;
    color: #EDEAE4 !important;
}
h3, h4, h5 {
    color: #CFCAC2 !important;
}

/* =========================
   BODY TEXT
========================= */
p, span, div, label {
    color: #D8D4CC !important;
}

/* =========================
   INPUTS – BOUTIQUE FEEL
========================= */
.stTextInput input,
.stTextArea textarea {
    background-color: #0F0F0F !important;
    color: #FFFFFF !important;
    border-radius: 14px !important;
    border: 1px solid #2A2A2A !important;
    padding: 12px !important;
}
.stTextInput input:focus,
.stTextArea textarea:focus {
    border-color: #C9A24D !important; /* gold */
    box-shadow: 0 0 0 1px #C9A24D;
}

/* =========================
   BUTTONS – GOLD ACCENT
========================= */
.stButton > button {
    background: linear-gradient(135deg, #C9A24D 0%, #E6C87A 100%) !important;
    color: #000000 !important;
    font-weight: 600;
    border-radius: 18px !important;
    padding: 0.65rem 1.6rem !important;
    border: none !important;
    transition: all 0.25s ease;
}
.stButton > button:hover {
    transform: translateY(-1px);
    box-shadow: 0 12px 30px rgba(201,162,77,0.35);
}

/* =========================
   METRICS – LUXURY CARDS
========================= */
[data-testid="stMetric"] {
    background: linear-gradient(180deg, #0E0E0E, #070707);
    border-radius: 20px;
    padding: 1.2rem;
    border: 1px solid #1F1F1F;
}
[data-testid="stMetricValue"] {
    color: #FFFFFF !important;
    font-size: 1.8rem !important;
}
[data-testid="stMetricDelta"] {
    color: #C9A24D !important;
}

/* =========================
   ALERTS – SUBTLE, NOT LOUD
========================= */
.stAlert {
    background-color: #0F0F0F !important;
    border-left: 3px solid #C9A24D !important;
    color: #FFFFFF !important;
    border-radius: 14px;
}

/* =========================
   EXPANDERS
========================= */
.streamlit-expanderHeader {
    background-color: #0E0E0E !important;
    border-radius: 14px !important;
    color: #FFFFFF !important;
    border: 1px solid #1F1F1F;
}

/* =========================
   PROGRESS BAR – GOLD LINE
========================= */
.stProgress > div > div {
    background: linear-gradient(90deg, #C9A24D, #E6C87A) !important;
}

/* =========================
   DATAFRAMES
========================= */
[data-testid="stDataFrame"] {
    background-color: #070707 !important;
    color: #FFFFFF !important;
    border-radius: 18px;
    border: 1px solid #1F1F1F;
}

/* =========================
   CAPTIONS – EDITORIAL
========================= */
.stCaption {
    color: #9E9A93 !important;
    font-size: 0.85rem;
    letter-spacing: 0.5px;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------
@st.cache_data
def load_data():
    df = pd.read_csv("indianfood.csv")

    df = df.rename(columns={
        "Dish Name": "food_name",
        "Calories (kcal)": "calories",
        "Protein (g)": "protein",
        "Carbohydrates (g)": "carbs",
        "Fats (g)": "fat",
        "Fibre (g)": "fiber",
        "Free Sugar (g)": "sugar",
        "Sodium (mg)": "sodium",
        "Calcium (mg)": "calcium",
        "Iron (mg)": "iron",
        "Vitamin C (mg)": "vitamin_c",
        "Folate (µg)": "folate"
    })

    df["food_name_lc"] = df["food_name"].str.lower().str.strip()
    return df


df = load_data()
if df.empty:
    st.error("❌ Dataset failed to load. Please check `indianfood.csv`")
    st.stop()

# --------------------------------------------------
# FOOD MAP (CLEANED & FIXED)
# --------------------------------------------------
FOOD_MAP = {
    "chapati": "Chapati/Roti",
    "roti": "Chapati/Roti",
    "paratha": "Plain parantha/paratha",
    "rice": "Boiled rice (Uble chawal)",
    "dal": "Washed moong dal (Dhuli moong ki dal)",
    "rajma": "Kidney bean curry (Rajmah curry)",
    "chole": "Chickpea curry (Chhole/chana)",
    "paneer": "Paneer curry",
    "palak paneer": "Paneer curry",
    "chicken curry": "Chicken curry",
    "chicken biryani": "Chicken biryani",
    "fish curry": "Fish curry (Machli curry)",
    "egg": "Boiled egg (Ubla anda)",
    "omelette": "Plain omelette/omlet",

    # Drinks
    "tea": "Hot tea (Garam Chai)",
    "coffee": "Steeped hot coffee",
    "lassi": "Sweet Lassi (Meethi lassi)",
    "buttermilk": "Lassi (salted)",

    # Milk FIXED
    "milk": "Milk",
    "doodh": "Milk",

    # Fruits
    "apple": "Stewed apple",
    "banana": "Banana milkshake (Kele milkshake)",
    "fruit salad": "Fruit salad (Phalon ka salaad)",

    # Snacks
    "samosa": "Potato samosa (Aloo ka samosa)",
    "pakora": "Onion pakora/pakoda (Pyaaz ke pakode)",
    "idli": "Idli",
    "dosa": "Plain dosa"
}

# --------------------------------------------------
# PORTION MULTIPLIERS
# --------------------------------------------------
PORTION_MULTIPLIERS = {
    "small": 0.7,
    "medium": 1.0,
    "large": 1.3,
    "half": 0.5,
    "quarter": 0.25,
    "double": 2.0
}

# --------------------------------------------------
# UTILITIES
# --------------------------------------------------
def normalize_text(text):
    return text.lower().strip()


def parse_food_item(text):
    parts = text.lower().split()
    qty = 1.0
    mult = 1.0

    if parts and parts[0].replace(".", "", 1).isdigit():
        qty = float(parts[0])
        if len(parts) > 2 and parts[1] in ["bowl", "plate", "cup", "glass"]:
            food = " ".join(parts[2:])
        else:
            food = " ".join(parts[1:])
    else:
        food = text

    if parts and parts[0] in PORTION_MULTIPLIERS:
        mult = PORTION_MULTIPLIERS[parts[0]]
        food = " ".join(parts[1:])

    return qty * mult, food


def fuzzy_match_food(query, threshold=0.6):
    query = normalize_text(query)

    if query in ["water", "pani", "paani"]:
        return pd.Series({k: 0 for k in df.columns}), 1.0

    if query in FOOD_MAP:
        mapped = FOOD_MAP[query]
        match = df[df["food_name_lc"].str.contains(mapped.lower(), na=False)]
        if not match.empty:
            return match.iloc[0], 0.95

    matches = get_close_matches(query, df["food_name_lc"].tolist(), n=1, cutoff=threshold)
    if matches:
        return df[df["food_name_lc"] == matches[0]].iloc[0], 0.8

    return None, 0.0


def calculate_rdi(age, sex, activity):
    base = 2600 if sex == "Male" else 2000
    factor = {"Sedentary": 0.9, "Moderate": 1.0, "Active": 1.1}[activity]

    return {
        "calories": base * factor,
        "protein": 56 if sex == "Male" else 50,
        "carbs": 275,
        "fat": 70,
        "fiber": 30 if sex == "Male" else 25,
        "sugar": 50
    }

# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------
st.sidebar.title("🥗 Nutrition Dashboard")
st.sidebar.markdown("### 👨‍💻 Made by Ali Kahoot")

age = st.sidebar.slider("Age", 2, 80, 25)
sex = st.sidebar.radio("Gender", ["Male", "Female"])
activity = st.sidebar.selectbox("Activity Level", ["Sedentary", "Moderate", "Active"])

analysis_mode = st.sidebar.radio(
    "Analysis Mode",
    ["Rule-Based Score", "Health Classification", "Both"]
)

rdi = calculate_rdi(age, sex, activity)

st.sidebar.markdown("---")
st.sidebar.subheader("🎯 Daily Targets")
for k, v in rdi.items():
    st.sidebar.write(f"**{k.capitalize()}**: {v:.0f}")

# --------------------------------------------------
# MAIN UI
# --------------------------------------------------
st.title("📊 Nutrition Monitoring Dashboard 🥗📈")

st.markdown("""
Enter foods separated by commas  
**Example:** `2 chapati, 1 bowl dal, 1 cup tea`
""")

user_input = st.text_area("🍽️ What did you eat today?")

# --------------------------------------------------
# PROCESS INPUT
# --------------------------------------------------
if user_input:
    items = [x.strip() for x in user_input.split(",") if x.strip()]

    totals = {k: 0.0 for k in rdi}
    matched, unmatched = [], []

    for item in items:
        qty, food = parse_food_item(item)
        row, conf = fuzzy_match_food(food)

        if row is not None:
            matched.append((item, row["food_name"], qty, conf))
            for k in totals:
                totals[k] += float(row.get(k, 0)) * qty
        else:
            unmatched.append(item)

    if unmatched:
        st.warning("⚠️ Could not match: " + ", ".join(unmatched))

    with st.expander("📋 Matched Foods"):
        for m in matched:
            st.write(f"✅ {m[0]} → {m[1]} (qty {m[2]:.1f}, {m[3]*100:.0f}%)")

    # --------------------------------------------------
    # SUMMARY
    # --------------------------------------------------
    st.subheader("📊 Nutrition Summary")

    cols = st.columns(3)
    for i, k in enumerate(totals):
        cols[i % 3].metric(
            k.capitalize(),
            f"{totals[k]:.1f}",
            f"{totals[k]-rdi[k]:+.1f}"
        )

    # --------------------------------------------------
    # HEALTH ANALYSIS
    # --------------------------------------------------
    st.markdown("---")
    st.subheader("🎯 Health Analysis")

    if analysis_mode in ("Rule-Based Score", "Both"):
        score = (
            totals["protein"] * 4 +
            totals["fiber"] * 3 -
            totals["sugar"] * 2 -
            totals["fat"] * 1.5
        )
        normalized = max(0, min(1, (score + 50) / 150))
        st.metric("📈 Health Score", f"{score:.1f}")
        st.progress(normalized)

    if analysis_mode in ("Health Classification", "Both"):
        healthy = (
            totals["fiber"] >= rdi["fiber"] * 0.8 and
            totals["sugar"] <= rdi["sugar"] and
            totals["fat"] <= rdi["fat"]
        )
        st.success("✅ Healthy Day" if healthy else "⚠️ Needs Improvement")

# --------------------------------------------------
# FOOTER
# --------------------------------------------------
st.markdown("---")
st.caption("🌟 Fuel your body. Track smart. Live better.")
