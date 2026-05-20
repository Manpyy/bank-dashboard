import streamlit as st
import pandas as pd
import plotly.express as px
import numpy as np

# =========================
# PAGE CONFIG
# =========================
st.set_page_config(
    page_title="Bank Executive Command Center",
    layout="wide"
)

# =========================
# BRIGHT POWER BI STYLE THEME
# =========================
st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #e0f2fe, #f8fafc);
    color: #0f172a;
}

h1 {
    color: #0f4c81;
    font-weight: 900;
}

h2, h3 {
    color: #2563eb;
}

div[data-testid="metric-container"] {
    background: white;
    border-radius: 14px;
    padding: 16px;
    box-shadow: 0px 4px 18px rgba(0,0,0,0.08);
    border-left: 5px solid #2563eb;
}

section[data-testid="stSidebar"] {
    background-color: white;
}

</style>
""", unsafe_allow_html=True)

st.title("🏦 Bank Executive Command Center — Southwest Ontario")

# =========================
# LOAD DATA
# =========================
df = pd.read_csv("data/td_branch_data.csv")

# Keep region only
df = df[df["Region"] == "Southwest Ontario"]

# =========================
# FEATURE ENGINEERING
# =========================
df["Profit"] = df["Sales"] - df["Cost"]
df["Margin"] = (df["Profit"] / df["Sales"]) * 100
df["Revenue_per_Customer"] = df["Sales"] / df["Customers"]
df["Efficiency"] = df["Transactions"] / df["Customers"]
df["Digital_Score"] = df["Digital_Usage"] * 100

# =========================
# SIDEBAR FILTERS
# =========================
st.sidebar.header("🎛 Filters")

branches = st.sidebar.multiselect("Branch", df["Branch"].unique(), df["Branch"].unique())
products = st.sidebar.multiselect("Product", df["Product"].unique(), df["Product"].unique())
channels = st.sidebar.multiselect("Channel", df["Channel"].unique(), df["Channel"].unique())

filtered = df[
    (df["Branch"].isin(branches)) &
    (df["Product"].isin(products)) &
    (df["Channel"].isin(channels))
]

# =========================
# KPI CARDS
# =========================
st.subheader("📊 Executive KPIs")

col1, col2, col3, col4 = st.columns(4)

col1.metric("💰 Sales", f"${filtered['Sales'].sum():,.0f}")
col2.metric("📈 Profit", f"${filtered['Profit'].sum():,.0f}")
col3.metric("📊 Margin %", f"{filtered['Margin'].mean():.2f}%")
col4.metric("👥 Customers", f"{filtered['Customers'].sum():,.0f}")

st.divider()

# =========================
# TAB SYSTEM
# =========================
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📊 Performance",
    "💳 Products",
    "📱 Digital",
    "⚠ Risk",
    "🏆 Leaderboard"
])

# =========================
# TAB 1 - PERFORMANCE
# =========================
with tab1:
    heat = filtered.groupby("Branch")[["Sales", "Profit", "Customers"]].sum().reset_index()

    fig = px.imshow(
        heat.set_index("Branch"),
        text_auto=True,
        color_continuous_scale="Blues",
        title="Branch Performance Heatmap"
    )

    st.plotly_chart(fig, use_container_width=True)

    fig2 = px.bar(
        filtered,
        x="Branch",
        y="Profit",
        color="Product",
        barmode="group",
        color_discrete_sequence=px.colors.qualitative.Set2
    )

    st.plotly_chart(fig2, use_container_width=True)

# =========================
# TAB 2 - PRODUCTS
# =========================
with tab2:
    product_kpi = filtered.groupby("Product")[["Sales", "Profit"]].sum().reset_index()

    fig = px.pie(
        product_kpi,
        names="Product",
        values="Profit",
        hole=0.4,
        color_discrete_sequence=px.colors.qualitative.Set3
    )

    st.plotly_chart(fig, use_container_width=True)

# =========================
# TAB 3 - DIGITAL
# =========================
with tab3:
    fig = px.bar(
        filtered,
        x="Branch",
        y="Digital_Score",
        color="Branch",
        color_discrete_sequence=["#2563eb", "#06b6d4", "#10b981", "#f59e0b"],
        title="Digital Adoption Score"
    )

    st.plotly_chart(fig, use_container_width=True)

# =========================
# TAB 4 - RISK
# =========================
with tab4:
    risk = filtered.groupby("Branch")[["Loan_Approval_Rate"]].mean().reset_index()

    fig = px.line(
        risk,
        x="Branch",
        y="Loan_Approval_Rate",
        markers=True,
        color_discrete_sequence=["red"],
        title="Loan Approval Rate"
    )

    st.plotly_chart(fig, use_container_width=True)

# =========================
# TAB 5 - LEADERBOARD (NEW ADDITION)
# =========================
with tab5:
    leaderboard = filtered.groupby("Branch").agg({
        "Sales": "sum",
        "Profit": "sum",
        "Customers": "sum",
        "Margin": "mean"
    }).reset_index()

    leaderboard["Performance Score"] = (
        leaderboard["Profit"] * 0.4 +
        leaderboard["Sales"] * 0.3 +
        leaderboard["Customers"] * 0.2 +
        leaderboard["Margin"] * 0.1
    )

    leaderboard = leaderboard.sort_values("Performance Score", ascending=False)

    best_branch = leaderboard.iloc[0]["Branch"]

    st.success(f"🏆 Top Performing Branch: {best_branch}")

    fig = px.bar(
        leaderboard,
        x="Branch",
        y="Performance Score",
        color="Performance Score",
        color_continuous_scale="Viridis",
        title="Branch Performance Leaderboard"
    )

    st.plotly_chart(fig, use_container_width=True)

    st.subheader("📉 Branches Requiring Coaching")

    avg_score = leaderboard["Performance Score"].mean()
    weak = leaderboard[leaderboard["Performance Score"] < avg_score]

    st.dataframe(weak)

    st.warning("Branches below average require coaching & efficiency improvement.")

# =========================
# DATA VIEW + DOWNLOAD
# =========================
with st.expander("📄 View Dataset"):
    st.dataframe(filtered)

csv = filtered.to_csv(index=False)

st.download_button(
    "⬇ Export Data",
    csv,
    "bank_dashboard.csv",
    "text/csv"
)