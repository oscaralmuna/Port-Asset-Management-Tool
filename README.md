# Port Asset Management Tool

A very simple **Streamlit** app for learning how asset management tools work
(and how to use Claude Code!). It reads asset data from a CSV file and shows
an asset register, a dashboard, and a search/filter section — no database
required.

## Project structure

```
Port-Asset-Management-Tool/
│
├── app.py                     # Main Streamlit app (UI + page layout)
├── assets.csv                 # Sample data: 60 fake port assets
├── requirements.txt           # Python dependencies
├── README.md                  # This file
└── utils/
    └── data_processing.py     # Data loading, filtering, and stats helpers
```

## Features

1. **Asset Register** — a table of every asset, with all its details
   (site, type, location, dates, condition, status).
2. **Dashboard**:
   - Total number of assets
   - Assets by asset type (bar chart)
   - Average condition rating
   - Overdue maintenance items
   - Assets due for maintenance in the next 30 days
   - Worst condition assets (top 5)
3. **Search / Filter** (in the sidebar) — filter the whole app by:
   - Site
   - Asset Type
   - Condition Rating (range slider)

All the dashboard numbers and the register table update live based on
whatever filters you choose.

### About the Condition Rating scale

`Condition_Rating` goes from **1 (Excellent)** to **5 (Very Poor)**. So a
*lower* average condition rating is a *good* sign, and the "worst condition
assets" are the ones with the *highest* rating (4s and 5s).

## How to run it locally

1. **Install Python** (3.9 or newer) if you don't already have it.

2. **Clone this repository and open a terminal in its folder:**

   ```bash
   git clone <your-repo-url>
   cd Port-Asset-Management-Tool
   ```

3. **(Recommended) Create and activate a virtual environment:**

   ```bash
   python3 -m venv venv

   # macOS / Linux
   source venv/bin/activate

   # Windows
   venv\Scripts\activate
   ```

4. **Install the dependencies:**

   ```bash
   pip install -r requirements.txt
   ```

5. **Run the app:**

   ```bash
   streamlit run app.py
   ```

6. Streamlit will print a local URL (usually `http://localhost:8501`) — open
   it in your browser to use the app.

## Using your own data

`assets.csv` is just sample/fake data to demonstrate the app. To use your
own assets, edit `assets.csv` (or replace it) while keeping the same column
headers:

```
Asset_ID, Asset_Name, Asset_Type, Site, Location, Purchase_Date,
Last_Maintenance_Date, Next_Maintenance_Date, Condition_Rating, Status, Manufacturer
```

Dates should be in `YYYY-MM-DD` format.

## Why this structure?

- **`app.py`** only handles the Streamlit UI (page layout, widgets, charts).
- **`utils/data_processing.py`** holds all the "business logic" (loading the
  CSV, filtering, computing stats) as small, testable functions.

Keeping these separate makes the code easier to read and is a common
pattern as apps grow beyond a single script.
