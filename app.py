"""
app.py
------
A very simple Port Asset Management Streamlit app.

This app reads asset data from a CSV file (assets.csv) and shows:
  1. An asset register table (all assets in a searchable/sortable table).
  2. A dashboard with key stats (totals, condition, maintenance status).
  3. A search/filter section to narrow the register by Site, Asset Type,
     and Condition Rating.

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
# Sidebar: Search / Filter section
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
# Every section below (dashboard + table) reacts to these filters.
filtered_df = filter_assets(
    assets_df,
    site=selected_site,
    asset_type=selected_type,
    min_condition=condition_range[0],
    max_condition=condition_range[1],
)

st.sidebar.markdown(f"**{len(filtered_df)}** of **{len(assets_df)}** assets match your filters.")

# ---------------------------------------------------------------------------
# Dashboard section
# ---------------------------------------------------------------------------
st.header("📊 Dashboard")

# --- Row 1: headline numbers ---
col1, col2, col3 = st.columns(3)

with col1:
    st.metric("Total Assets", get_total_assets(filtered_df))

with col2:
    st.metric("Average Condition Rating", get_average_condition(filtered_df))

overdue_df = get_overdue_maintenance(filtered_df, today)
with col3:
    st.metric("Overdue Maintenance Items", len(overdue_df))

# --- Row 2: assets by type + upcoming maintenance ---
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
            use_container_width=True,
        )
    else:
        st.info("No assets due for maintenance in the next 30 days.")

# --- Row 3: overdue list + worst condition assets ---
col6, col7 = st.columns(2)

with col6:
    st.subheader("⚠️ Overdue Maintenance")
    if len(overdue_df) > 0:
        st.dataframe(
            overdue_df[["Asset_ID", "Asset_Name", "Site", "Next_Maintenance_Date"]],
            hide_index=True,
            use_container_width=True,
        )
    else:
        st.info("No overdue maintenance items. Nice work!")

with col7:
    st.subheader("🔴 Worst Condition Assets")
    worst_df = get_worst_condition_assets(filtered_df, top_n=5)
    st.dataframe(
        worst_df[["Asset_ID", "Asset_Name", "Site", "Condition_Rating", "Status"]],
        hide_index=True,
        use_container_width=True,
    )

st.divider()

# ---------------------------------------------------------------------------
# Asset register section
# ---------------------------------------------------------------------------
st.header("📋 Asset Register")
st.write(f"Showing {len(filtered_df)} asset(s) based on the filters in the sidebar.")
st.dataframe(filtered_df, hide_index=True, use_container_width=True)
