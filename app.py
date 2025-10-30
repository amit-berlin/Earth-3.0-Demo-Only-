import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime
import time

# -----------------------------
# 🎨 Page Config
# -----------------------------
st.set_page_config(page_title="Earth 3.0 — Agentic ESG Board Index", layout="wide")

# -----------------------------
# 🧭 Header
# -----------------------------
st.markdown(
    """
    <h1 style='text-align:center;color:#001F3F;'>🌍 Earth 3.0 — Board ESG Audit Index</h1>
    <p style='text-align:center;color:gray;'>Demo Dashboard | Agentic Digital Twin Governance Platform</p>
    """, unsafe_allow_html=True
)

# -----------------------------
# ⚙️ Sidebar Controls
# -----------------------------
st.sidebar.header("Earth 3.0 — Controls")

org = st.sidebar.selectbox("Organization", ["Acme Global", "NextGen Motors", "BluePlanet ESG", "FutureTech Industries"])
st.sidebar.markdown("---")

# -----------------------------
# 🔁 Refresh Button (Safe Version)
# -----------------------------
if st.sidebar.button("🔄 Refresh Data"):
    st.info("""
    🔐 **Demo Mode Only:**  
    Real-time refresh is disabled.  
    Connect to the **Agentic Digital Twin Self-Governing RAG** to fetch live data from:  
    **ERP, SAP, Salesforce, Finance, Supply Chain, Sales, Marketing, PDM, PLM, ISO, and ESG Systems.**
    """)

# -----------------------------
# 🧩 Generate Mock Data
# -----------------------------
def generate_mock_data():
    np.random.seed(42)
    categories = ["Finance", "AI Governance", "Climate", "Equity", "Sustainability"]
    data = {cat: np.random.randint(60, 95, 10) for cat in categories}
    return pd.DataFrame(data)

df = generate_mock_data()

# -----------------------------
# 🧾 Executive Summary
# -----------------------------
avg_fin = df["Finance"].mean()
avg_climate = df["Climate"].mean()
avg_index = df.mean().mean()

if avg_index > 85:
    status_color = "🟢 Excellent"
elif avg_index > 75:
    status_color = "🟡 Stable"
else:
    status_color = "🔴 Needs Action"

summary = f"""
**Earth 3.0 Board Summary — {datetime.utcnow():%B %Y}**

> Global ESG readiness: {status_color}  
> Finance stability: {avg_fin:.1f} | Climate resilience: {avg_climate:.1f}  
> Average Global Index: {avg_index:.1f}  
> **Recommendation:** Strengthen AI governance alignment and regenerative practices.
"""
st.info(summary)

# -----------------------------
# 📊 KPI Sparklines
# -----------------------------
st.subheader("📈 ESG Performance Trends")

spark_data = pd.DataFrame(
    np.random.randint(60, 95, (10, 5)),
    columns=["Finance", "AI Governance", "Climate", "Equity", "Sustainability"]
)
st.line_chart(spark_data)

# -----------------------------
# 🧠 AI Narrative Insights
# -----------------------------
st.subheader("🧠 Narrative Intelligence")
insights = [
    "AI governance in Asia showing strong upward trend.",
    "Climate-finance coupling improving in G7 economies.",
    "Equity index volatility linked to digital inclusion gaps.",
    "Sustainability leaders show 2.5× faster capital inflow.",
    "Regenerative supply chains outperform traditional models by 18%."
]
st.success(f"**Insight:** {np.random.choice(insights)}")

# -----------------------------
# 🧾 ESG Table Snapshot
# -----------------------------
st.subheader("📋 ESG Audit Snapshot")
st.dataframe(df.style.highlight_max(axis=0, color="#00B894"))

# -----------------------------
# 💡 Engagement Layer (Demo)
# -----------------------------
st.sidebar.markdown("---")
st.sidebar.button("📈 Generate Scenario Report (Demo)")
st.sidebar.button("🌍 Simulate Next Quarter (Demo)")

st.sidebar.info("""
🧩 *Full automation & RAG connectivity available in the Enterprise version.*  
Integrate Earth 3.0 with **Agentic Twin, SAP, Salesforce, ISO 42001, and ESG APIs**.
""")

# -----------------------------
# 🌐 Footer Branding
# -----------------------------
st.markdown(
    """
    <div style='text-align:center;color:gray;font-size:13px;margin-top:40px;'>
    Earth 3.0 © 2025 | Designed by <b>Agentic Labs</b> — The Future of Governance.
    </div>
    """, unsafe_allow_html=True
)
