"""
data_processing.py
-------------------
Helper functions for loading and analyzing the asset register.

Keeping all the "data logic" in this file (instead of app.py) makes the
Streamlit app easier to read: app.py just calls these functions and
displays the results.
"""

import datetime
import pandas as pd


def load_data(csv_path: str) -> pd.DataFrame:
    """
    Read the assets CSV file into a pandas DataFrame.

    We also convert the date columns from plain text (e.g. "2024-01-30")
    into real Python date objects, so we can do date math later
    (e.g. "is this maintenance date in the past?").
    """
    df = pd.read_csv(csv_path)

    date_columns = ["Purchase_Date", "Last_Maintenance_Date", "Next_Maintenance_Date"]
    for column in date_columns:
        df[column] = pd.to_datetime(df[column]).dt.date

    return df


def filter_assets(
    df: pd.DataFrame,
    site: str = "All",
    asset_type: str = "All",
    min_condition: int = 1,
    max_condition: int = 5,
) -> pd.DataFrame:
    """
    Return a filtered copy of the asset DataFrame based on the
    Search / Filter section of the app.

    "All" means "don't filter on this column".
    """
    filtered = df.copy()

    if site != "All":
        filtered = filtered[filtered["Site"] == site]

    if asset_type != "All":
        filtered = filtered[filtered["Asset_Type"] == asset_type]

    filtered = filtered[
        (filtered["Condition_Rating"] >= min_condition)
        & (filtered["Condition_Rating"] <= max_condition)
    ]

    return filtered


def get_total_assets(df: pd.DataFrame) -> int:
    """Total number of assets in the (filtered) register."""
    return len(df)


def get_assets_by_type(df: pd.DataFrame) -> pd.Series:
    """Count of assets grouped by Asset_Type, sorted from most to least common."""
    return df["Asset_Type"].value_counts()


def get_average_condition(df: pd.DataFrame) -> float:
    """
    Average condition rating across all assets.

    Reminder of our scale: 1 = Excellent condition, 5 = Very Poor condition.
    So a LOWER average is actually a GOOD thing.
    """
    if len(df) == 0:
        return 0.0
    return round(df["Condition_Rating"].mean(), 2)


def get_overdue_maintenance(df: pd.DataFrame, today: datetime.date = None) -> pd.DataFrame:
    """
    Assets whose Next_Maintenance_Date has already passed (overdue).
    """
    if today is None:
        today = datetime.date.today()

    overdue = df[df["Next_Maintenance_Date"] < today]
    return overdue.sort_values("Next_Maintenance_Date")


def get_upcoming_maintenance(
    df: pd.DataFrame, today: datetime.date = None, days_ahead: int = 30
) -> pd.DataFrame:
    """
    Assets due for maintenance between today and `days_ahead` days from now
    (defaults to the next 30 days).
    """
    if today is None:
        today = datetime.date.today()

    cutoff = today + datetime.timedelta(days=days_ahead)
    upcoming = df[
        (df["Next_Maintenance_Date"] >= today) & (df["Next_Maintenance_Date"] <= cutoff)
    ]
    return upcoming.sort_values("Next_Maintenance_Date")


def get_worst_condition_assets(df: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    """
    The `top_n` assets in the worst condition (highest Condition_Rating,
    since 5 = Very Poor on our 1-5 scale).
    """
    return df.sort_values("Condition_Rating", ascending=False).head(top_n)
