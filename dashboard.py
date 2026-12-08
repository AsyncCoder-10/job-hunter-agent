import streamlit as st
import pandas as pd
import subprocess
import os
import sys
import time

st.set_page_config(page_title="Job Hunter Dashboard", page_icon="🎯", layout="wide")

EXCEL_FILE = "job_tracker.xlsx"

# ============================================================
# UI THEME (styling only - no functional changes)
# ============================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&display=swap');
    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
    .block-container { padding-top: 1.5rem; padding-bottom: 2rem; }

    .hero {
        background: linear-gradient(135deg, #4f46e5 0%, #7c3aed 50%, #db2777 100%);
        padding: 1.8rem 2rem; border-radius: 18px; color: white;
        box-shadow: 0 10px 30px rgba(79,70,229,.25); margin-bottom: 1.5rem;
        animation: fadeIn .6s ease-out;
    }
    .hero h1 { margin: 0; font-size: 2.2rem; font-weight: 800; color: white; }
    .hero p  { margin: .4rem 0 0; opacity: .9; font-size: 1.05rem; }

    div[data-testid="stMetric"] {
        background: var(--secondary-background-color);
        border: 1px solid rgba(124,58,237,.15);
        border-left: 5px solid #7c3aed;
        padding: 1rem 1.2rem; border-radius: 14px;
        box-shadow: 0 2px 10px rgba(0,0,0,.05);
        transition: transform .2s ease, box-shadow .2s ease;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 10px 24px rgba(124,58,237,.18);
    }
    div[data-testid="stMetricValue"] { font-weight: 800; color: #7c3aed; }

    .section-title {
        font-size: 1.25rem; font-weight: 700; margin: 1.2rem 0 .6rem;
        display: flex; align-items: center; gap: .5rem;
    }
    .pill {
        background: #ede9fe; color: #5b21b6; border-radius: 999px;
        padding: .1rem .7rem; font-size: .85rem; font-weight: 700;
    }

    .stButton > button {
        border-radius: 12px; font-weight: 700; padding: .7rem 1rem;
        background: linear-gradient(135deg, #4f46e5, #7c3aed);
        color: white; border: none; transition: all .2s ease;
    }
    .stButton > button:hover {
        transform: scale(1.03); color: white;
        box-shadow: 0 8px 20px rgba(124,58,237,.35);
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e1b4b 0%, #312e81 100%);
    }
    section[data-testid="stSidebar"] * { color: #e0e7ff; }
    .side-card {
        background: rgba(255,255,255,.08); border-radius: 12px;
        padding: .9rem 1rem; margin-top: 1rem; font-size: .9rem; line-height: 1.5;
    }

    div[data-testid="stDataEditor"], div[data-testid="stDataFrame"] {
        border-radius: 14px; overflow: hidden;
        box-shadow: 0 2px 12px rgba(0,0,0,.06);
    }
    .stTabs [data-baseweb="tab"] { font-weight: 600; font-size: 1rem; }

    @keyframes fadeIn { from {opacity:0; transform: translateY(-8px);} to {opacity:1; transform:none;} }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
        <h1>🎯 Job Hunter Command Center</h1>
        <p>Run the agent, filter your jobs, and click to apply directly!</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# --- SIDEBAR: RUN AGENT ---
st.sidebar.markdown("## 🤖 Agent Controls")
st.sidebar.caption("Launch the scraper to pull fresh listings from job boards.")
if st.sidebar.button(
    "🚀 Run Scraper Agent Now", use_container_width=True, key="run_agent_btn"
):
    with st.spinner(
        "Agent is running... Searching job boards. This may take 2-3 minutes."
    ):
        # Force UTF-8 encoding to prevent emoji crashes on Windows
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        process = subprocess.Popen(
            [sys.executable, "main.py"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            env=env,
        )
        stdout, stderr = process.communicate()

        if process.returncode == 0:
            st.sidebar.success("✅ Agent run complete! Data updated.")
            time.sleep(1)
            st.rerun()
        else:
            st.sidebar.error("❌ Agent encountered an error.")
            st.sidebar.text(stderr)

st.sidebar.markdown(
    """
    <div class="side-card">
    <b>💡 Quick tips</b><br>
    • Filter by status, role or source<br>
    • Change <b>Status</b> right in the table<br>
    • Edits auto-save to Excel<br>
    • Close the Excel file before editing here
    </div>
    """,
    unsafe_allow_html=True,
)

# --- MAIN DASHBOARD ---
if not os.path.exists(EXCEL_FILE):
    st.info(
        "👋 **No data found yet.** Click **'🚀 Run Scraper Agent Now'** in the sidebar to get started."
    )
else:
    df = pd.read_excel(EXCEL_FILE)

    # --- METRICS ---
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("📦 Total Jobs Found", len(df))

    if "Status" in df.columns:
        applied_count = len(df[df["Status"] == "Applied"])
        new_count = len(df[df["Status"] == "New"])
        col2.metric("📨 Jobs Applied", applied_count)
        col3.metric("🆕 New Jobs to Review", new_count)
    else:
        col2.metric("📨 Jobs Applied", 0)
        col3.metric("🆕 New Jobs to Review", len(df))

    col4.metric(
        "🕒 Latest Scrape",
        str(df["Date Found"].max()) if "Date Found" in df.columns else "N/A",
    )

    # Application progress bar (display only)
    if "Status" in df.columns and len(df) > 0:
        progressed = int(df["Status"].isin(["Applied", "Interview", "Rejected"]).sum())
        st.progress(
            progressed / len(df),
            text=f"🏁 Pipeline progress: {progressed} of {len(df)} jobs actioned",
        )

    # --- FILTERS ---
    with st.container(border=True):
        st.markdown(
            '<div class="section-title">🔍 Filter Jobs</div>', unsafe_allow_html=True
        )
        filter_col1, filter_col2, filter_col3 = st.columns(3)

        with filter_col1:
            status_filter = st.multiselect(
                "📌 Status",
                options=df["Status"].unique() if "Status" in df.columns else [],
                default=["New"] if "Status" in df.columns else [],
            )
        with filter_col2:
            role_filter = st.multiselect(
                "💼 Search Query",
                options=df["Search Role"].unique()
                if "Search Role" in df.columns
                else [],
            )
        with filter_col3:
            source_filter = st.multiselect(
                "🌐 Source (Website)",
                options=df["Source"].unique() if "Source" in df.columns else [],
            )

    filtered_df = df.copy()
    if status_filter and "Status" in df.columns:
        filtered_df = filtered_df[filtered_df["Status"].isin(status_filter)]
    if role_filter and "Search Role" in df.columns:
        filtered_df = filtered_df[filtered_df["Search Role"].isin(role_filter)]
    if source_filter and "Source" in df.columns:
        filtered_df = filtered_df[filtered_df["Source"].isin(source_filter)]

    tab_jobs, tab_insights = st.tabs(["📋 Job Listings", "📊 Insights"])

    with tab_jobs:
        # --- DATA TABLE ---
        st.markdown(
            f'<div class="section-title">📋 Job Listings <span class="pill">{len(filtered_df)} results</span></div>',
            unsafe_allow_html=True,
        )
        st.caption("✏️ You can edit the 'Status' column directly in the table below.")

    edited_df = st.data_editor(
        filtered_df,
        column_config={
            "URL": st.column_config.LinkColumn(
                "Apply Here 🔗",
                display_text="Click to Apply",
                validate="^https://.*",  # <--- This FORCES it to be an external link
            ),
            "Status": st.column_config.SelectboxColumn(
                "Status",
                options=["New", "Applied", "Interview", "Rejected"],
                required=True,
            ),
            "Title": st.column_config.TextColumn("Job Title", width="medium"),
            "Company": st.column_config.TextColumn("Company", width="medium"),
        },
        hide_index=True,
        use_container_width=True,
        key="job_editor_main",
    )

    with tab_insights:
        # Read-only charts from the loaded data
        ch1, ch2 = st.columns(2)
        with ch1:
            st.markdown(
                '<div class="section-title">📌 Jobs by Status</div>',
                unsafe_allow_html=True,
            )
            if "Status" in df.columns:
                st.bar_chart(df["Status"].value_counts(), color="#7c3aed")
            else:
                st.caption("No 'Status' column in data.")
        with ch2:
            st.markdown(
                '<div class="section-title">🌐 Jobs by Source</div>',
                unsafe_allow_html=True,
            )
            if "Source" in df.columns:
                st.bar_chart(df["Source"].value_counts(), color="#db2777")
            else:
                st.caption("No 'Source' column in data.")

    # --- SAVE CHANGES BACK TO EXCEL ---
    if not edited_df.equals(filtered_df):
        try:
            # Map changes back to the main dataframe using the URL as the unique identifier
            status_map = dict(zip(edited_df["URL"], edited_df["Status"]))
            df["Status"] = df["URL"].map(status_map).fillna(df["Status"])

            # Save to Excel
            df.to_excel(EXCEL_FILE, index=False)
            st.toast("✅ Status updates saved to Excel!", icon="💾")
            st.success("✅ Status updates saved to Excel!")
            time.sleep(1)
            st.rerun()
        except PermissionError:
            st.error(
                "⚠️ **Action Required:** Please close the `job_tracker.xlsx` file in Microsoft Excel. The dashboard cannot save your changes while the file is open!"
            )
        except Exception as e:
            st.error(f"⚠️ An unexpected error occurred while saving: {e}")
