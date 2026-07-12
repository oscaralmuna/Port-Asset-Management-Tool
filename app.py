"""
app.py
------
A very simple Port Asset Management Streamlit app.

This app reads asset data from a CSV file (assets.csv) and shows four tabs:
  1. Dashboard   - key stats (totals, condition, maintenance status). Shown
                    first, so it's what you see when the app opens.
  2. Asset Register - a searchable/sortable table of every asset.
  3. Documentation   - upload & browse reference documents per Site + Asset Type.
  4. Inspection Reports - upload & browse inspection reports per Site + Asset Type.

The sidebar's Search & Filter section (Site, Asset Type, Condition Rating)
applies to the Dashboard and Asset Register tabs.

Run it with:
    streamlit run app.py
"""

import datetime

import pandas as pd
import streamlit as st

from utils.data_processing import (
    load_data,
    filter_assets,
    get_total_assets,
    get_assets_by_type,
    get_average_condition,
    get_overdue_maintenance,
    get_upcoming_maintenance,
    get_worst_condition_assets,
)
from utils.file_storage import (
    ALLOWED_EXTENSIONS,
    save_uploaded_file,
    list_files,
    delete_file,
)

# ---------------------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------------------
st.set_page_config(page_title="Port Asset Management", page_icon="⚓", layout="wide")

st.title("⚓ Port Asset Management Tool")
st.caption("A simple asset register & maintenance dashboard built with Streamlit.")

# ---------------------------------------------------------------------------
# Load the data
# ---------------------------------------------------------------------------
# @st.cache_data means Streamlit will only re-read the CSV when the file
# changes, instead of on every single interaction (faster app).
@st.cache_data
def get_data():
    return load_data("assets.csv")


assets_df = get_data()
today = datetime.date.today()

# ---------------------------------------------------------------------------
# Sidebar: Search / Filter section (used by Dashboard + Asset Register)
# ---------------------------------------------------------------------------
st.sidebar.header("🔍 Search & Filter")

site_options = ["All"] + sorted(assets_df["Site"].unique().tolist())
selected_site = st.sidebar.selectbox("Site", site_options)

type_options = ["All"] + sorted(assets_df["Asset_Type"].unique().tolist())
selected_type = st.sidebar.selectbox("Asset Type", type_options)

st.sidebar.write("Condition Rating (1 = Excellent, 5 = Very Poor)")
condition_range = st.sidebar.slider(
    "Condition Rating range", min_value=1, max_value=5, value=(1, 5)
)

# Apply the filters chosen above to create the working DataFrame.
# The Dashboard and Asset Register tabs both react to these filters.
filtered_df = filter_assets(
    assets_df,
    site=selected_site,
    asset_type=selected_type,
    min_condition=condition_range[0],
    max_condition=condition_range[1],
)

st.sidebar.markdown(f"**{len(filtered_df)}** of **{len(assets_df)}** assets match your filters.")


# ---------------------------------------------------------------------------
# Reusable UI for the Documentation / Inspection Reports tabs.
#
# Both tabs work the same way (pick a Site + Asset Type, upload files,
# browse what's already there) and only differ in which folder they save
# to, so we share one function instead of writing the UI code twice.
# ---------------------------------------------------------------------------
def render_file_repository(base_dir: str, description: str, key_prefix: str):
    st.write(description)
    st.caption(f"Accepted file types: {', '.join(ALLOWED_EXTENSIONS)}")

    # Pick which Site + Asset Type "folder" of the repository to work with.
    sites = sorted(assets_df["Site"].unique().tolist())
    selected_site = st.selectbox("Site", sites, key=f"{key_prefix}_site")

    types_at_site = sorted(
        assets_df.loc[assets_df["Site"] == selected_site, "Asset_Type"].unique().tolist()
    )
    selected_type = st.selectbox("Asset Type", types_at_site, key=f"{key_prefix}_type")

    st.subheader(f"Upload files for {selected_type} @ {selected_site}")
    with st.form(key=f"{key_prefix}_upload_form", clear_on_submit=True):
        uploaded_files = st.file_uploader(
            "Choose one or more files",
            type=ALLOWED_EXTENSIONS,
            accept_multiple_files=True,
            key=f"{key_prefix}_uploader",
        )
        submitted = st.form_submit_button("Upload")

    if submitted:
        if uploaded_files:
            for uploaded_file in uploaded_files:
                save_uploaded_file(base_dir, selected_site, selected_type, uploaded_file)
            st.success(f"Uploaded {len(uploaded_files)} file(s).")
            st.rerun()
        else:
            st.warning("Please choose at least one file before clicking Upload.")

    st.subheader(f"Files on record for {selected_type} @ {selected_site}")
    files = list_files(base_dir, selected_site, selected_type)

    if not files:
        st.info("No files uploaded yet for this Asset Type / Site combination.")
        return

    header_cols = st.columns([4, 2, 2, 2, 1])
    header_cols[0].markdown("**File name**")
    header_cols[1].markdown("**Size**")
    header_cols[2].markdown("**Uploaded**")

    for file_info in files:
        row = st.columns([4, 2, 2, 2, 1])
        row[0].write(file_info["name"])
        row[1].write(f"{file_info['size_kb']} KB")
        row[2].write(file_info["modified"].strftime("%Y-%m-%d %H:%M"))

        with open(file_info["path"], "rb") as f:
            file_bytes = f.read()

        row[3].download_button(
            "Download",
            data=file_bytes,
            file_name=file_info["name"],
            key=f"{key_prefix}_download_{selected_site}_{selected_type}_{file_info['name']}",
        )

        if row[4].button("🗑️", key=f"{key_prefix}_delete_{selected_site}_{selected_type}_{file_info['name']}"):
            delete_file(file_info["path"])
            st.rerun()


# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
tab_dashboard, tab_register, tab_docs, tab_inspections = st.tabs(
    ["🏠 Dashboard", "📋 Asset Register", "📁 Documentation", "🔍 Inspection Reports"]
)

# --- Dashboard tab (shown by default when the app opens) ---
with tab_dashboard:
    # Row 1: headline numbers
    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric("Total Assets", get_total_assets(filtered_df))

    with col2:
        st.metric("Average Condition Rating", get_average_condition(filtered_df))

    overdue_df = get_overdue_maintenance(filtered_df, today)
    with col3:
        st.metric("Overdue Maintenance Items", len(overdue_df))

    # Row 2: assets by type + upcoming maintenance
    col4, col5 = st.columns(2)

    with col4:
        st.subheader("Assets by Type")
        st.bar_chart(get_assets_by_type(filtered_df))

    with col5:
        st.subheader("Due for Maintenance in the Next 30 Days")
        upcoming_df = get_upcoming_maintenance(filtered_df, today, days_ahead=30)
        st.metric("Upcoming (next 30 days)", len(upcoming_df))
        if len(upcoming_df) > 0:
            st.dataframe(
                upcoming_df[["Asset_ID", "Asset_Name", "Site", "Next_Maintenance_Date"]],
                hide_index=True,
                width='stretch',
            )
        else:
            st.info("No assets due for maintenance in the next 30 days.")

    # Row 3: overdue list + worst condition assets
    col6, col7 = st.columns(2)

    with col6:
        st.subheader("⚠️ Overdue Maintenance")
        if len(overdue_df) > 0:
            st.dataframe(
                overdue_df[["Asset_ID", "Asset_Name", "Site", "Next_Maintenance_Date"]],
                hide_index=True,
                width='stretch',
            )
        else:
            st.info("No overdue maintenance items. Nice work!")

    with col7:
        st.subheader("🔴 Worst Condition Assets")
        worst_df = get_worst_condition_assets(filtered_df, top_n=5)
        st.dataframe(
            worst_df[["Asset_ID", "Asset_Name", "Site", "Condition_Rating", "Status"]],
            hide_index=True,
            width='stretch',
        )

# --- Asset Register tab ---
with tab_register:
    st.write(f"Showing {len(filtered_df)} asset(s) based on the filters in the sidebar.")
    st.dataframe(filtered_df, hide_index=True, width='stretch')

# --- Documentation tab ---
with tab_docs:
    render_file_repository(
        base_dir="documents",
        description=(
            "Upload reference documents for a specific Asset Type at a specific Site "
            "(manuals, drawings, photos, specs, etc.) so they're all in one organized place."
        ),
        key_prefix="docs",
    )

# --- Inspection Reports tab ---
with tab_inspections:
    render_file_repository(
        base_dir="inspection_reports",
        description=(
            "Upload inspection reports for a specific Asset Type at a specific Site, "
            "so you always have access to the full inspection history in one place."
        ),
        key_prefix="insp",
    )
