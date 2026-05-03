"""
Privacy Advisor — Sri Lanka
============================
Streamlit application using the 16-module pipeline architecture.

Module 1  (User Input):  This file — collects inputs via Streamlit UI
Module 11 (Output):      This file — renders results via Streamlit UI
"""

import html
import json
import os
import streamlit as st
import streamlit.components.v1 as components
from modules.pipeline import Pipeline
from modules.relevance_matrix import get_clauses_for_tag, get_tags_for_clause



def _load_config() -> dict:
    path = os.path.abspath(os.path.join(os.path.dirname(__file__), "data", "config.json"))
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


APP_CONFIG = _load_config()

st.set_page_config(
    page_title="Privacy Advisor - Sri Lanka",
    page_icon="🛡️",
    layout="centered",
    initial_sidebar_state="collapsed",
)


@st.cache_resource
def init_pipeline():
    """Initialize pipeline with progress indicator for user visibility."""
    with st.spinner("🔄 Loading Privacy Advisor models and data..."):
        return Pipeline()


pipeline = init_pipeline()

# ---- Global styles for Premium High-Fidelity UI ----
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    html, body, [data-testid="stAppViewContainer"], [data-testid="stMain"] {
        background-color: #0b0f1a !important;
        color: #e8eaf0;
        font-family: 'Inter', sans-serif;
    }
    
    .block-container {
        max-width: 800px;
        padding-top: 2rem;
    }

    /* Risk Banner */
    .risk-banner {
        background: #121629;
        border: 1px solid rgba(255,255,255,0.05);
        border-radius: 32px;
        padding: 3rem;
        text-align: center;
        margin-bottom: 2rem;
        position: relative;
        overflow: hidden;
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
    }
    .risk-banner::before {
        content: "";
        position: absolute;
        inset: 0;
        background: radial-gradient(circle at bottom, rgba(30, 37, 77, 0.4), transparent);
        pointer-events: none;
    }
    .risk-score {
        font-size: 100px;
        font-weight: 900;
        line-height: 1;
        margin-bottom: 0.5rem;
        letter-spacing: -0.05em;
        position: relative;
        z-index: 10;
    }
    .risk-level {
        font-size: 24px;
        font-weight: 900;
        letter-spacing: 0.25em;
        text-transform: uppercase;
        margin-bottom: 2rem;
        position: relative;
        z-index: 10;
    }
    .risk-desc {
        font-size: 16px;
        color: #6b7a99;
        line-height: 1.6;
        max-width: 500px;
        margin: 0 auto;
        position: relative;
        z-index: 10;
    }

    /* Metric Grid */
    .metric-row {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 1rem;
        margin-bottom: 2rem;
    }
    .metric-box {
        background: rgba(26, 33, 51, 0.6);
        border: 1px solid rgba(255,255,255,0.05);
        border-radius: 12px;
        padding: 2rem;
        text-align: center;
    }
    .metric-val {
        font-size: 36px;
        font-weight: 900;
        color: #ffffff;
        margin-bottom: 0.5rem;
    }
    .metric-label {
        font-size: 11px;
        font-weight: 700;
        color: #6b7a99;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }

    /* Scenario Card */
    .scenario-card {
        background: rgba(26, 33, 51, 0.6);
        border: 1px solid rgba(255,255,255,0.05);
        border-left: 4px solid #10b981;
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        position: relative;
    }
    .scenario-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 0.5rem;
    }
    .scenario-label {
        font-size: 10px;
        font-family: 'JetBrains Mono', monospace;
        font-weight: 700;
        color: #6b7a99;
        text-transform: uppercase;
        letter-spacing: 0.15em;
    }
    .scenario-conf {
        text-align: right;
    }
    .scenario-conf-val {
        color: #10b981;
        font-weight: 900;
        font-size: 20px;
        line-height: 1;
    }
    .scenario-conf-label {
        font-size: 10px;
        color: #6b7a99;
        text-transform: uppercase;
        font-family: 'JetBrains Mono', monospace;
    }
    .scenario-title {
        font-size: 20px;
        font-weight: 900;
        color: #ffffff;
        text-transform: uppercase;
        letter-spacing: -0.02em;
    }

    /* Exposed Data */
    .exposed-box {
        background: rgba(26, 33, 51, 0.6);
        border: 1px solid rgba(255,255,255,0.05);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 2rem;
    }
    .badge-red {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        background: rgba(127, 29, 29, 0.4);
        border: 1px solid rgba(239, 68, 68, 0.2);
        color: #f87171;
        padding: 0.4rem 0.8rem;
        border-radius: 8px;
        font-size: 13px;
        font-weight: 600;
        margin: 0.25rem;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 2rem;
        background-color: transparent;
        border-bottom: 1px solid rgba(255,255,255,0.05);
    }
    .stTabs [data-baseweb="tab"] {
        height: auto;
        padding-bottom: 1rem;
        background-color: transparent !important;
        border: none !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        color: #6b7a99 !important;
    }
    .stTabs [aria-selected="true"] {
        color: #ffffff !important;
    }
    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #ef4444 !important;
        height: 2px !important;
    }

    /* Clause Card */
    .clause-card {
        background: rgba(26, 33, 51, 0.6);
        border: 1px solid rgba(255,255,255,0.05);
        border-left: 4px solid #10b981;
        border-radius: 12px;
        padding: 2rem;
        margin-bottom: 1.5rem;
    }
    .clause-id {
        font-size: 20px;
        font-weight: 800;
        color: #ffffff;
        margin-bottom: 0.5rem;
    }
    .clause-badges {
        display: flex;
        gap: 0.5rem;
        margin-bottom: 1rem;
    }
    .badge-primary {
        background: rgba(79, 124, 255, 0.2);
        color: #4f7cff;
        font-size: 10px;
        font-weight: 900;
        padding: 0.2rem 0.6rem;
        border-radius: 4px;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    .badge-direct {
        background: rgba(16, 185, 129, 0.2);
        border: 1px solid rgba(16, 185, 129, 0.2);
        color: #10b981;
        font-size: 10px;
        font-weight: 900;
        padding: 0.2rem 0.6rem;
        border-radius: 4px;
        text-transform: uppercase;
        letter-spacing: 0.1em;
    }
    .penalty-block {
        background: rgba(127, 29, 29, 0.3);
        border: 1px solid rgba(239, 68, 68, 0.1);
        border-radius: 12px;
        padding: 1.25rem;
        margin-top: 1.5rem;
        color: #f87171;
        font-weight: 700;
        font-size: 14px;
        display: flex;
        gap: 1rem;
    }

    /* Utils */
    .jetbrains { font-family: 'JetBrains Mono', monospace; }
</style>
""", unsafe_allow_html=True)


_TAG_LABELS = {
    "name": "Full Name",
    "id": "ID / NIC",
    "phone": "Phone",
    "email": "Email",
    "addr": "Address",
    "dob": "Birth Date",
    "username": "Username",
    "location": "Location",
}

_SCENARIO_TITLES = {
    "IDENTITY_IMPERSONATION": "Identity Impersonation",
    "IMAGE_ABUSE": "Image Abuse",
    "ACCOUNT_MISUSE": "Account Misuse",
    "DATABASE_BREACH": "Database Breach",
    "UNAUTHORIZED_DATA_PROCESSING": "Unauthorized Data Processing",
    "GENERAL_EXPOSURE": "General Data Exposure",
}

_SCENARIO_DESCRIPTIONS = {
    "IDENTITY_IMPERSONATION": "Someone is actively impersonating the victim or using their identity fraudulently. This triggers specific criminal provisions under the Online Safety Act.",
    "GENERAL_EXPOSURE": "Personal data has been made accessible publicly or to unauthorized parties. The context suggests general exposure rather than a targeted attack.",
}

def _full_law(code: str, fallback: str) -> str:
    mapping = {
        "PDPA": "Personal Data Protection Act, No. 9 of 2022",
        "OSA": "Online Safety Act, No. 9 of 2024",
        "CCA": "Computer Crime Act, No. 24 of 2007",
        "TCA": "Telecommunications Act No. 25 of 1991",
        "ETA": "Electronic Transactions Act No. 19 of 2006",
        "RTI": "Right to Information Act, No. 12 of 2016",
    }
    return mapping.get(code, fallback or code)


# =====================================================================
# SIDEBAR (CLEAN & MINIMAL)
# =====================================================================
with st.sidebar:
    st.markdown("<h2 style='margin-bottom:0.5rem;'>Advisor Control</h2>", unsafe_allow_html=True)
    st.info("Select exposed data categories on the main screen to begin analysis.")
    st.divider()
    if st.button("🔄 Reset Analysis", use_container_width=True):
        st.rerun()


# =====================================================================
# MAIN UI
# =====================================================================

# ---- Header ----
st.markdown("""
<div style='display:flex; flex-direction:column; align-items:center; margin-bottom:3rem; padding-top:2rem;'>
    <div style='display:flex; align-items:center; gap:0.75rem; margin-bottom:1rem;'>
        <div style='width:40px; height:40px; background:rgba(79,124,255,0.1); border:1px solid rgba(79,124,255,0.2); border-radius:10px; display:flex; items-center; justify-content:center; font-size:20px; padding:6px;'>🛡️</div>
        <h1 style='font-size:28px; font-weight:900; margin:0; letter-spacing:-0.02em;'>Privacy Advisor</h1>
    </div>
    <div style='font-family:"JetBrains Mono", monospace; font-size:11px; font-weight:700; color:#6b7a99; text-transform:uppercase; letter-spacing:0.4em;'>Sri Lanka</div>
</div>
""", unsafe_allow_html=True)


# ---- Module 1: User Input ----
st.markdown("<div class='section-title'>1. Data Exposure Categories</div>", unsafe_allow_html=True)
st.write("Identify which personal data categories were leaked or accessed.")

col1, col2 = st.columns(2)
with col1:
    f_name = st.checkbox("Full Name", help="Name used in legal documents or official profiles")
    f_id = st.checkbox("ID / NIC Number", help="National Identity Card or Passport number")
    f_phone = st.checkbox("Phone Number", help="Personal or primary contact number")
    f_email = st.checkbox("Email Address", help="Private or work email exposed in leak")
with col2:
    f_addr = st.checkbox("Physical Address", help="Home or work location information")
    f_dob = st.checkbox("Date of Birth", help="Official birth date used for identity verification")
    f_user = st.checkbox("Username / Handle", help="Social media or platform-specific identifier")
    f_loc = st.checkbox("Real-time Location", help="GPS or precise location tracking data")

st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
exp_special = st.expander("⚠️ Advanced Incident Flags")
with exp_special:
    impersonate = st.checkbox("Active Impersonation", help="Someone is using your name/photo to deceive others")
    img_exposed = st.checkbox("Private Images Exposed", help="Photos or videos shared without consent")
    platform_text = st.text_input("Platform Name", placeholder="e.g. Facebook, Telegram, WhatsApp Group", help="Where did the incident occur?")


# =====================================================================
# PIPELINE EXECUTION
# =====================================================================
selected_tags = []
if f_name: selected_tags.append("name")
if f_id: selected_tags.append("id")
if f_phone: selected_tags.append("phone")
if f_email: selected_tags.append("email")
if f_addr: selected_tags.append("addr")
if f_dob: selected_tags.append("dob")
if f_user: selected_tags.append("username")
if f_loc: selected_tags.append("location")

if st.button("🔍 Analyze My Risk", use_container_width=True, type="primary"):
    if not selected_tags and not impersonate and not img_exposed:
        st.error("Please select at least one data category or incident flag.")
        st.stop()

    # Step 1: Execute Pipeline
    result = pipeline.run(
        tags=selected_tags,
        impersonate=impersonate,
        img_exposed=img_exposed,
        platform=platform_text
    )

    # Step 2: Extract results
    severity = result["severity"]
    scenario = result["scenario"]
    clauses = result["matched_clauses"]
    detected_scenarios = result.get("detected_scenarios", [])
    supporting_clauses = result.get("supporting_clauses", [])
    related_clauses = result.get("related_clauses", [])
    compliance_alert = result.get("compliance_alert")

    scenario_key = scenario.get("scenario_category", "GENERAL_EXPOSURE")
    scenario_title = _SCENARIO_TITLES.get(scenario_key, scenario_key.replace("_", " ").title())
    
    # ---- RESULTS HEADER (centered Risk Report) ----
    st.divider()
    st.markdown("""
    <div style='display:flex; align-items:center; justify-content:center; gap:0.75rem; margin:3rem 0;'>
        <div style='font-size:32px;'>🛡️</div>
        <h2 style='font-size:32px; font-weight:900; margin:0; color:#ffffff;'>Risk Report</h2>
    </div>
    """, unsafe_allow_html=True)

    # ---- Risk Banner (Image 1 Style) ----
    st.markdown(f"""
    <div class='risk-banner'>
        <div class='risk-score' style='color:{severity["color"]};'>{severity["score"]}</div>
        <div class='risk-level' style='color:{severity["color"]};'>{severity["level"]}</div>
        <div class='risk-desc'>{scenario.get('scenario_description', severity['desc'])}</div>
    </div>
    """, unsafe_allow_html=True)

    # ---- Compliance Alert (Image 1 Style) ----
    if compliance_alert:
        alert_text = compliance_alert.get("explainability_summary", str(compliance_alert))
        st.markdown(f"""
        <div style='background:#131929; border:1px solid rgba(255,255,255,0.05); border-left:4px solid #f5a623; border-radius:12px; padding:2rem; margin-bottom:2rem;'>
            <div style='display:flex; align-items:center; gap:0.75rem; margin-bottom:1rem;'>
                <div style='font-size:18px;'>🚨</div>
                <div style='font-size:11px; font-family:"JetBrains Mono", monospace; font-weight:900; color:#f5a623; text-transform:uppercase; letter-spacing:0.15em;'>Compliance Alert</div>
            </div>
            <div style='font-size:14px; color:#6b7a99; line-height:1.6;'>{alert_text}</div>
        </div>
        """, unsafe_allow_html=True)

    # ---- Incident Type (Image 1 Style) ----
    primary_ds = detected_scenarios[0] if detected_scenarios else {"key": scenario_key, "confidence": 0.75}
    ds_conf_val = int(primary_ds.get("confidence", 0.75) * 100)
    
    st.markdown(f"""
    <div class='scenario-card'>
        <div class='scenario-header'>
            <div class='scenario-label'>Incident Type</div>
            <div class='scenario-conf'>
                <div class='scenario-conf-val'>{ds_conf_val}%</div>
                <div class='scenario-conf-label'>Confidence</div>
            </div>
        </div>
        <div style='display:flex; items-center; gap:0.75rem;'>
            <div style='font-size:24px;'>🧠</div>
            <div class='scenario-title'>{scenario_title}</div>
        </div>
        <div style='height:4px; background:rgba(255,255,255,0.05); border-radius:4px; margin-top:1.25rem; overflow:hidden;'>
            <div style='width:{ds_conf_val}%; height:100%; background:#10b981;'></div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # ---- Metrics Grid (Image 1 Style) ----
    st.markdown(f"""
    <div class='metric-row'>
        <div class='metric-box'><div class='metric-val'>{len(selected_tags)}</div><div class='metric-label'>Data Types Exposed</div></div>
        <div class='metric-box'><div class='metric-val'>{len(detected_scenarios) or 1}</div><div class='metric-label'>Scenarios Detected</div></div>
        <div class='metric-box'><div class='metric-val'>{len(clauses)}</div><div class='metric-label'>Laws Triggered</div></div>
    </div>
    """, unsafe_allow_html=True)

    # ---- Exposed Data Tags (Image 1 Style) ----
    tag_pills = "".join(
        f"<div class='badge-red'>⚠️ {_TAG_LABELS.get(t, t)}</div>"
        for t in selected_tags
    )
    if impersonate:
        tag_pills += "<div class='badge-red'>⚠️ Impersonation</div>"
    
    st.markdown(f"""
    <div class='exposed-box'>
        <div class='scenario-label' style='margin-bottom:1rem;'>Exposed Data Inputs</div>
        <div style='display:flex; flex-wrap:wrap; gap:0.5rem;'>{tag_pills}</div>
    </div>
    """, unsafe_allow_html=True)

    # ---- Detected Scenarios List (Image 2 Style) ----
    st.markdown("<div style='display:flex; items-center; gap:0.5rem; margin:2rem 0 1rem 0;'><div style='font-size:16px;'>🔍</div><div class='scenario-label' style='color:#6b7a99;'>Detected Scenarios</div></div>", unsafe_allow_html=True)
    if detected_scenarios:
        for i, ds in enumerate(detected_scenarios):
            ds_key = ds["key"]
            ds_conf = ds.get("confidence", 0.82)
            ds_title = _SCENARIO_TITLES.get(ds_key, ds_key.replace("_", " ").title())
            ds_desc = _SCENARIO_DESCRIPTIONS.get(ds_key, "Context suggests specific incident patterns matched.")
            conf_pct = int(ds_conf * 100)
            st.markdown(f"""
            <div class='scenario-card' style='border-left-color:{"#10b981" if i==0 else "#f5a623"};'>
                <div class='scenario-header' style='margin-bottom:0.25rem;'>
                    <div style='font-size:18px; font-weight:800; color:white;'>{ds_title}</div>
                    <div style='color:#10b981; font-weight:900; font-family:"JetBrains Mono", monospace; font-size:12px;'>{conf_pct}% confidence</div>
                </div>
                <div style='font-size:14px; color:#6b7a99; line-height:1.6;'>{ds_desc}</div>
                {"<div class='badge-primary' style='margin-top:1rem; width:fit-content;'>Primary</div>" if i==0 else ""}
            </div>
            """, unsafe_allow_html=True)

    # =====================================================================
    # TABBED SECTIONS (Image 2-4 Styles)
    # =====================================================================
    recommendations = result.get("recommendations", [])
    tab_clauses, tab_explanations, tab_recs, tab_related = st.tabs([
        f"⚖️ Legal Clauses ({len(clauses)})",
        "🧠 Why It Applies",
        f"📋 Recommendations ({len(recommendations)})",
        f"🔗 Supporting ({len(supporting_clauses)})",
    ])

    with tab_clauses:
        st.markdown(f"<div class='scenario-label' style='margin-bottom:1rem; opacity:0.6;'>{len(clauses)} directly applicable · 0 supporting</div>", unsafe_allow_html=True)
        for i, clause in enumerate(clauses, 1):
            law_code = clause.get("law_code", "")
            section = clause.get("section", "")
            title = clause.get("title", "")
            penalty = clause.get("penalty", "")
            rel_score = clause.get("relevance_score", 1.0)
            confidence = clause.get("confidence", 0.97)
            
            st.markdown(f"""
            <div class='clause-card'>
                <div style='display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:1rem;'>
                    <div class='clause-id'>{i}. {_full_law(law_code, "")} — Section {section}</div>
                    <div style='display:flex; gap:0.5rem;'>
                        <div class='badge-primary'>PRIMARY</div>
                        <div class='badge-direct'>DIRECT</div>
                    </div>
                </div>
                <div style='color:#6b7a99; font-weight:500; font-size:14px; margin-bottom:1rem;'>{title}</div>
                <div class='badge-direct' style='background:rgba(16,185,129,0.1); border:none; padding:2px 8px; margin-bottom:1.5rem;'>Impersonation</div>
                
                <div style='display:grid; grid-template-columns:1fr 1fr; gap:2rem; margin-bottom:1.5rem;'>
                    <div>
                        <div class='scenario-label' style='font-size:9px; margin-bottom:4px;'>Relevance: {rel_score:.3f}</div>
                        <div style='height:4px; background:rgba(255,255,255,0.05); border-radius:4px; overflow:hidden;'>
                            <div style='width:{int(rel_score*100)}%; height:100%; background:#10b981;'></div>
                        </div>
                    </div>
                    <div>
                        <div class='scenario-label' style='font-size:9px; margin-bottom:4px;'>Confidence: {confidence:.3f}</div>
                        <div style='height:4px; background:rgba(255,255,255,0.05); border-radius:4px; overflow:hidden;'>
                            <div style='width:{int(confidence*100)}%; height:100%; background:#10b981;'></div>
                        </div>
                    </div>
                </div>
                
                <div style='background:#1e263d; border:1px solid rgba(255,255,255,0.05); padding:0.75rem; border-radius:8px; text-align:center; font-size:11px; font-weight:900; color:#6b7a99; text-transform:uppercase; letter-spacing:0.1em;'>
                    📄 Relevant Clause
                </div>
                
                {f"<div class='penalty-block'><div style='font-size:18px;'>⚠️</div><div><span style='letter-spacing:0.1em; font-size:11px;'>PENALTY:</span> {penalty}</div></div>" if penalty else ""}
            </div>
            """, unsafe_allow_html=True)

    with tab_explanations:
        for i, clause in enumerate(clauses, 1):
            expl = clause.get("explanation_text", {})
            st.markdown(f"""
            <div class='clause-card' style='border-left-color:#4f7cff; padding:2.5rem;'>
                <div style='display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:1.5rem;'>
                    <div style='font-size:20px; font-weight:800; color:#4f7cff;'>{_full_law(clause["law_code"], "")} — Section {clause["section"]}</div>
                    <div class='badge-red' style='background:rgba(127,29,29,0.2); border:1px solid rgba(239,68,68,0.1);'><div style='font-size:14px;'>⚖️</div><span style='font-size:11px; font-black; text-transform:uppercase; letter-spacing:0.1em;'>Criminal Offence</span></div>
                </div>
                <div style='color:#6b7a99; font-weight:500; font-size:14px; margin-bottom:2rem;'>{clause["title"]}</div>
                <div style='font-size:18px; color:#e8eaf0; line-height:1.6; margin-bottom:2rem;'>{expl.get("why_relevant", clause.get("explanation", ""))}</div>
                {f"<div style='background:rgba(255,255,255,0.03); border:1px solid rgba(255,255,255,0.05); border-radius:12px; padding:2rem; font-style:italic; color:#6b7a99; font-size:14px; line-height:1.6;'>&quot;{expl.get('existing_explanation', '')}&quot;</div>" if expl.get("existing_explanation") else ""}
            </div>
            """, unsafe_allow_html=True)

    with tab_recs:
        for r in recommendations:
            st.markdown(f"""
            <div style='margin-bottom:2rem;'>
                <h4 style='font-size:18px; font-weight:800; color:white; margin-bottom:1.5rem;'>{r["category"]}</h4>
                <div class='clause-card' style='border-left-color:#ef4444; padding:2.5rem;'>
                    <div style='display:flex; items-center; gap:0.75rem; margin-bottom:1.5rem;'>
                        <div style='width:12px; height:12px; background:#ef4444; border-radius:50%; box-shadow:0 0 10px rgba(239,68,68,0.5);'></div>
                        <div style='font-size:11px; font-black; color:#ef4444; text-transform:uppercase; letter-spacing:0.2em;'>{r.get("priority", "URGENT")}</div>
                    </div>
                    <div style='font-size:18px; font-weight:500; color:white; line-height:1.6; margin-bottom:2rem;'>{r["action"]}</div>
                    <div style='border-top:1px solid rgba(255,255,255,0.05); pt-6;'>
                        <div class='scenario-label' style='margin-bottom:1rem; font-size:9px;'>Legal Basis</div>
                        <div style='display:flex; flex-wrap:wrap; gap:0.5rem;'>
                           <div class='badge-primary' style='background:rgba(79,124,255,0.1); border:1px solid rgba(79,124,255,0.1);'>{clauses[0]["law_code"]} — Section {clauses[0]["section"]}</div>
                        </div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with tab_related:
        for sc in supporting_clauses:
            st.markdown(f"""
            <div class='clause-card' style='border-left-color:#6b7280; padding:1.5rem; display:flex; justify-content:space-between; align-items:center;'>
                <div>
                    <div style='font-weight:700; color:white;'>{sc["law_code"]} — Section {sc["section"]}</div>
                    <div style='font-size:12px; color:#6b7a99;'>{sc["title"]}</div>
                </div>
                <div class='badge-primary' style='background:transparent; border:1px solid rgba(79,124,255,0.2); font-size:9px;'>{sc.get("relationship", "SUPPORTING")}</div>
            </div>
            """, unsafe_allow_html=True)
