import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime, timedelta

# ----------------------------
# App Configuration
# ----------------------------
st.set_page_config(
    page_title="Cyber Threat Monitor",
    page_icon="🛡️",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        color: #1f4e79;
        text-align: center;
        margin-bottom: 1rem;
        font-weight: bold;
    }
    .section-title {
        font-size: 1.3rem;
        color: #2c3e50;
        margin-top: 1rem;
        margin-bottom: 0.5rem;
        border-bottom: 2px solid #2980b9;
        padding-bottom: 5px;
    }
    .info-box {
        background-color: #ecf0f1;
        padding: 12px;
        margin: 10px 0;
        border-radius: 6px;
        border-left: 5px solid #2980b9;
    }
    .highlight {
        font-weight: bold;
        color: #c0392b;
    }
</style>
""", unsafe_allow_html=True)


# ----------------------------
# Generate synthetic cyber data
# ----------------------------
def create_data():
    np.random.seed(123)

    # Dates (past 45 days)
    end_date = datetime.now()
    start_date = end_date - timedelta(days=45)
    dates = pd.date_range(start=start_date, end=end_date)

    attacks = ["Phishing", "SQL Injection", "Ransomware", "Brute Force", "Spyware", "Insider Threat"]
    risk_levels = ["Low", "Medium", "High", "Critical"]
    statuses = ["Detected", "Mitigated", "Monitoring"]

    df = pd.DataFrame({
        "Incident_ID": range(1, 151),
        "Date": np.random.choice(dates, 150),
        "Attack_Type": np.random.choice(attacks, 150),
        "Risk": np.random.choice(risk_levels, 150, p=[0.4, 0.3, 0.2, 0.1]),
        "Status": np.random.choice(statuses, 150),
        "Affected_System": np.random.choice(["Laptop", "Server", "Database", "Cloud VM"], 150),
        "Response_Time(hrs)": np.random.randint(1, 48, 150)
    })

    df = df.sort_values("Date")
    return df


data = create_data()

# ----------------------------
# Header
# ----------------------------
st.markdown("<h1 class='main-title'>🛡️ Cyber Threat Monitoring Dashboard</h1>", unsafe_allow_html=True)

st.markdown("""
<div class='info-box'>
This dashboard helps track and analyze recent cybersecurity incidents.  
It visualizes attack types, severity distribution, response efficiency, and affected systems.
</div>
""", unsafe_allow_html=True)


# ----------------------------
# Sidebar Filters
# ----------------------------
with st.sidebar:
    st.title("🔍 Filters")

    days = st.slider("Show incidents from last (days):", 7, 45, 30)
    cutoff = datetime.now() - timedelta(days=days)
    filtered = data[data["Date"] >= cutoff]

    selected_risk = st.multiselect("Risk Levels", data["Risk"].unique(), default=list(data["Risk"].unique()))
    selected_attacks = st.multiselect("Attack Types", data["Attack_Type"].unique(),
                                      default=list(data["Attack_Type"].unique()))

    filtered = filtered[
        (filtered["Risk"].isin(selected_risk)) &
        (filtered["Attack_Type"].isin(selected_attacks))
    ]


# ----------------------------
# Metrics Section
# ----------------------------
st.markdown("<h2 class='section-title'>📊 Incident Overview</h2>", unsafe_allow_html=True)

col1, col2, col3, col4 = st.columns(4)

total = len(filtered)
critical = len(filtered[filtered["Risk"] == "Critical"])
high = len(filtered[filtered["Risk"] == "High"])
avg_response = round(filtered["Response_Time(hrs)"].mean(), 1) if total > 0 else 0

col1.metric("Total Incidents", total)
col2.metric("Critical Incidents", critical)
col3.metric("High Incidents", high)
col4.metric("Avg. Response Time (hrs)", avg_response)


# ----------------------------
# Charts Section
# ----------------------------
col1, col2 = st.columns(2)

with col1:
    st.markdown("<h2 class='section-title'>🎯 Risk Distribution</h2>", unsafe_allow_html=True)
    if not filtered.empty:
        fig = px.pie(filtered, names="Risk", title="Risk Levels", color="Risk",
                     color_discrete_map={"Low": "green", "Medium": "orange", "High": "red", "Critical": "purple"})
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No incidents to show.")

with col2:
    st.markdown("<h2 class='section-title'>🛠️ Attack Types</h2>", unsafe_allow_html=True)
    if not filtered.empty:
        attack_count = filtered["Attack_Type"].value_counts().reset_index()
        attack_count.columns = ["Attack", "Count"]
        fig = px.bar(attack_count, x="Attack", y="Count", color="Attack", title="Most Frequent Attacks")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.warning("No incidents to show.")


# ----------------------------
# Incident Timeline
# ----------------------------
st.markdown("<h2 class='section-title'>📅 Incident Timeline</h2>", unsafe_allow_html=True)

if not filtered.empty:
    timeline = filtered.groupby([filtered["Date"].dt.date, "Risk"]).size().reset_index(name="Count")
    fig = px.line(timeline, x="Date", y="Count", color="Risk", markers=True, title="Daily Incidents Over Time")
    st.plotly_chart(fig, use_container_width=True)
else:
    st.warning("No data for timeline.")


# ----------------------------
# Severity Score (Unique Feature)
# ----------------------------
st.markdown("<h2 class='section-title'>⚡ Incident Severity Score</h2>", unsafe_allow_html=True)

if not filtered.empty:
    severity_map = {"Low": 1, "Medium": 2, "High": 3, "Critical": 5}
    filtered["Score"] = filtered["Risk"].map(severity_map) * filtered["Response_Time(hrs)"]
    avg_score = round(filtered["Score"].mean(), 2)
    st.success(f"📌 The average Incident Severity Score is **{avg_score}** (higher = more dangerous)")
else:
    st.info("No incidents to calculate severity score.")


# ----------------------------
# Recent Incidents Table
# ----------------------------
st.markdown("<h2 class='section-title'>📋 Recent Incidents</h2>", unsafe_allow_html=True)

if not filtered.empty:
    st.dataframe(filtered[["Date", "Attack_Type", "Risk", "Affected_System", "Status", "Response_Time(hrs)"]].tail(10),
                 use_container_width=True)
else:
    st.warning("No recent incidents to display.")
