# app.py
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import io
import time
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# ---------------------------
# App config & minimal styling
# ---------------------------
st.set_page_config(page_title="Earth 3.0 — Board Audit Index", layout="wide", initial_sidebar_state="expanded")

PRIMARY = "#001F3F"
ACCENT = "#00B894"
ALERT = "#FF6B6B"
BG = "#F5F6FA"

st.markdown(f"""
<style>
body {{ background-color: {BG}; }}
.report-title {{ font-size:22px; font-weight:700; color:{PRIMARY}; }}
.kpi-card {{ background: white; padding:14px; border-radius:10px; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }}
.small-muted {{ color: #6b7280; font-size:13px; }}
</style>
""", unsafe_allow_html=True)

# ---------------------------
# Helpers: fake data & scoring
# ---------------------------
@st.cache_data(ttl=60*10)
def generate_time_series(seed=42, periods=12):
    np.random.seed(seed)
    base = np.linspace(60, 85, periods)
    noise = np.random.normal(0, 3, (periods, 5))
    cols = ['AI Governance', 'ESG-AI Integration', 'Data Privacy', 'Explainability', 'Carbon Traceability']
    df = pd.DataFrame(base.reshape(-1,1) + noise, columns=cols)
    df.index = pd.date_range(end=datetime.utcnow().date(), periods=periods, freq='M')
    df = df.clip(lower=1, upper=100)
    return df.round(1)

def compute_earth3_scores(latest_row):
    # Map each metric approximate score 1..5 based on thresholds
    def to_score(v):
        if v < 30: return 1
        if v < 50: return 2
        if v < 70: return 3
        if v < 85: return 4
        return 5
    scores = {col: to_score(latest_row[col]) for col in latest_row.index}
    # Add derived KPIs to reach 10 items (we will duplicate mapping with different names)
    # Keep stable order: 10 KPI list in final display will be consistent with article
    return scores

def governance_readiness_percentage(scores_map):
    # There are 10 KPIs. We'll map the 5 core metrics to multiple KPI names to produce 10 overall scores.
    # This is intentionally simple and transparent for MVP.
    mapping = {
        "AI Governance Framework": scores_map['AI Governance'],
        "ESG–AI Integration": scores_map['ESG-AI Integration'],
        "Data Ethics & Privacy": scores_map['Data Privacy'],
        "Explainability & Transparency": scores_map['Explainability'],
        "Carbon & Resource Traceability": scores_map['Carbon Traceability'],
        "AI Bias & Fairness Audit": scores_map['AI Governance'],
        "Agentic Automation Oversight": scores_map['AI Governance'],
        "Cross-Functional Accountability": scores_map['ESG-AI Integration'],
        "Stakeholder Transparency & Reporting": scores_map['Explainability'],
        "AI-Driven Risk & Resilience Modeling": scores_map['Carbon Traceability'],
    }
    total = sum(mapping.values())
    pct = (total / (5 * 10)) * 100  # max 50 points -> 100%
    return pct, mapping

# ---------------------------
# App state & sidebar
# ---------------------------
if 'seed' not in st.session_state:
    st.session_state.seed = 42
if 'org_name' not in st.session_state:
    st.session_state.org_name = "Acme Global"
if 'last_sim' not in st.session_state:
    st.session_state.last_sim = datetime.utcnow().isoformat()

st.sidebar.title("Earth 3.0 — Controls")
st.sidebar.text_input("Organization", key="org_name")
if st.sidebar.button("🔁 Refresh Data"):
    st.session_state.seed += 1
    st.session_state.last_sim = datetime.utcnow().isoformat()
    st.experimental_rerun()

with st.sidebar.expander("Beta Signup"):
    with st.form("beta_form"):
        name = st.text_input("Your name")
        email = st.text_input("Email")
        role = st.selectbox("Role", ["Board Member", "CIO", "CFO", "CISO", "CSO", "Investor", "Other"])
        submit = st.form_submit_button("Join Beta")
        if submit:
            # In production, write to DB; here we fake-store in session
            if 'beta_signups' not in st.session_state:
                st.session_state.beta_signups = []
            st.session_state.beta_signups.append({"name": name, "email": email, "role": role, "time": datetime.utcnow().isoformat()})
            st.success("Thanks — we've recorded your interest. We will invite selected boards for live pilots.")

st.sidebar.markdown("---")
st.sidebar.markdown("### Export & Actions")
if st.sidebar.button("📄 Generate PDF Summary"):
    st.session_state.generate_pdf = True
if st.sidebar.button("📈 Simulate Next Quarter"):
    # simulate: bump seed and small sleep for 'latency'
    st.session_state.seed += 7
    # fake latency for enterprise feel
    time.sleep(0.7)
    st.session_state.last_sim = datetime.utcnow().isoformat()
    st.experimental_rerun()

# ---------------------------
# Data & core computations
# ---------------------------
df = generate_time_series(seed=st.session_state.seed, periods=12)
latest = df.iloc[-1]
scores_map = compute_earth3_scores(latest)
pct, mapping = governance_readiness_percentage(scores_map)

# ---------------------------
# Header & Executive summary
# ---------------------------
col1, col2 = st.columns([4,1])
with col1:
    st.markdown(f"<div class='report-title'>Earth 3.0 Board Audit Index — {st.session_state.org_name}</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='small-muted'>Auto-generated: {datetime.utcnow():%B %d, %Y} • Last simulation: {st.session_state.last_sim.split('T')[0]}</div>", unsafe_allow_html=True)
with col2:
    st.metric("Governance Readiness", f"{pct:.0f}%", delta=f"{pct-75:.0f} pts vs target")

# Executive summary auto-card
status_color = "strong" if pct >= 71 else ("developing" if pct >= 41 else "emerging")
avg_fin = latest.mean()
avg_climate = latest['Carbon Traceability']
global_index = pct

summary = f"""
**Earth 3.0 Board Summary — {datetime.utcnow():%B %Y}**

> Global readiness is **{status_color.upper()}** with an index of **{global_index:.0f}%**.
> Finance proxy (avg core metrics): **{avg_fin:.1f}** | Carbon traceability proxy: **{avg_climate:.1f}**.
> Recommended focus: strengthen AI governance frameworks, continuous bias audits, and real-time Scope 1–3 traceability.
"""
st.info(summary)

# ---------------------------
# KPI Cards + Sparklines
# ---------------------------
st.markdown("### KPI Sparklines & Trends")
kpi_cols = st.columns(5)
for i, col_name in enumerate(df.columns):
    with kpi_cols[i]:
        latest_val = latest[col_name]
        # small chart
        fig = px.line(df[[col_name]], y=col_name, labels={'index':'Date'}, height=140)
        fig.update_layout(margin=dict(l=0,r=0,t=10,b=0), template="simple_white", xaxis=dict(showticklabels=False))
        st.markdown(f"<div class='kpi-card'><strong>{col_name}</strong><div class='small-muted'>Latest: {latest_val}</div></div>", unsafe_allow_html=True)
        st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

st.markdown("---")

# ---------------------------
# 10-point checklist table (compact)
# ---------------------------
st.markdown("### 10-Point Earth 3.0 Checklist (Self-audit)")
check_cols = st.columns([3,1,2])
with check_cols[0]:
    st.write("Metric")
with check_cols[1]:
    st.write("Score (1-5)")
with check_cols[2]:
    st.write("Benefit")

# Display mapping in simple table
kpi_table = []
for k, v in mapping.items():
    kpi_table.append({"Metric": k, "Score": v, "Benefit": "See article: improved trust, reduced risk, resilience"})
kpi_df = pd.DataFrame(kpi_table)
st.dataframe(kpi_df, use_container_width=True, height=220)

# ---------------------------
# Simulated 'Actionable Next Steps' & CTA
# ---------------------------
st.markdown("### Actionable Next Steps")
st.markdown("""
1. Run this dashboard in your Audit Committee and record a baseline score.  
2. Prioritize 3 KPIs for the next quarter (AI Governance, Bias Audit, Carbon Traceability).  
3. Request an "Earth 3.0 Board Workshop" — present the PDF summary to your Board.  
""")

# Download PDF generation (text-only executive summary)
def make_pdf_bytes(org_name, summary_text, score):
    buffer = io.BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    c.setFont("Helvetica-Bold", 16)
    c.drawString(40, height - 60, f"Earth 3.0 Board Summary — {org_name}")
    c.setFont("Helvetica", 11)
    c.drawString(40, height - 80, f"Generated: {datetime.utcnow():%B %d, %Y}")
    text = c.beginText(40, height - 120)
    for line in summary_text.split("\n"):
        text.textLine(line)
    c.drawText(text)
    c.setFont("Helvetica-Bold", 12)
    c.drawString(40, 140, f"Governance Readiness Score: {score:.0f}%")
    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()

if 'generate_pdf' in st.session_state and st.session_state.generate_pdf:
    pdf_bytes = make_pdf_bytes(st.session_state.org_name, summary, pct)
    st.download_button("Download Executive Summary (PDF)", data=pdf_bytes, file_name="earth3_summary.pdf", mime="application/pdf")
    # reset flag
    st.session_state.generate_pdf = False

# ---------------------------
# Footer and investor polish
# ---------------------------
st.markdown("---")
footer_col1, footer_col2 = st.columns([3,1])
with footer_col1:
    st.markdown("<div style='font-size:13px;color:#6b7280;'>Earth 3.0 • Agentic Labs — Demo MVP • Use this baseline to run your board self-assessment and invite cross-functional owners to respond.</div>", unsafe_allow_html=True)
with footer_col2:
    st.markdown("<div style='text-align:right;color:gray;font-size:12px;'>© Earth 3.0 — 2025</div>", unsafe_allow_html=True)

# ---------------------------
# Optional: display beta signups (developer)
# ---------------------------
if st.sidebar.checkbox("Show signups (dev)"):
    st.sidebar.write(st.session_state.get('beta_signups', []))
