# Port Asset Management Tool

A very simple **Streamlit** app for learning how asset management tools work
(and how to use Claude Code!). It reads asset data from a CSV file and shows
a dashboard, an asset register, and document/inspection report repositories
— no database required.

The app opens with the **Dashboard** tab active, and has four tabs in total:
Dashboard, Asset Register, Documentation, and Inspection Reports.

## Project structure

```
Port-Asset-Management-Tool/
│
├── app.py                     # Main Streamlit app (UI + all four tabs)
├── assets.csv                 # Sample data: 60 fake port assets
├── requirements.txt           # Python dependencies
├── README.md                  # This file
├── documents/                 # Uploaded documentation, organized by Site/Asset Type
├── inspection_reports/        # Uploaded inspection reports, organized by Site/Asset Type
└── utils/
    ├── data_processing.py     # Data loading, filtering, and stats helpers
    └── file_storage.py        # Save/list/delete helpers for uploaded files
```

## Features

1. **🏠 Dashboard** (the default/home tab):
   - Total number of assets
   - Assets by asset type (bar chart)
   - Average condition rating
   - Overdue maintenance items
   - Assets due for maintenance in the next 30 days
   - Worst condition assets (top 5)
2. **📋 Asset Register** — a table of every asset, with all its details
   (site, type, location, dates, condition, status).
3. **📁 Documentation** — upload and browse reference documents (manuals,
   drawings, photos, specs, etc.) organized by Site + Asset Type, so you
   always have relevant documentation for a given asset type in one place.
4. **🔍 Inspection Reports** — upload and browse past inspection reports,
   also organized by Site + Asset Type.
5. **Search / Filter** (in the sidebar) — filters the Dashboard and Asset
   Register tabs by:
   - Site
   - Asset Type
   - Condition Rating (range slider)

All the dashboard numbers and the register table update live based on
whatever filters you choose in the sidebar.

### How Documentation & Inspection Reports work

Both tabs work the same way:

1. Pick a **Site** and an **Asset Type** from the dropdowns.
2. Upload one or more files (accepted types: png, jpg, jpeg, pdf, doc, docx,
   xls, xlsx) and click **Upload**.
3. Files are saved on disk under `documents/<Site>/<Asset Type>/` (or
   `inspection_reports/<Site>/<Asset Type>/`) and immediately show up in the
   list below, where you can download or delete them.

Uploaded files are tracked in git along with the rest of the project, so
they travel with the repository. If you plan to store a lot of large or
sensitive files, consider excluding these folders from git later (add
`documents/` and `inspection_reports/` to `.gitignore`).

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

- **`app.py`** only handles the Streamlit UI (tabs, widgets, charts).
- **`utils/data_processing.py`** holds the asset register "business logic"
  (loading the CSV, filtering, computing stats) as small, testable functions.
- **`utils/file_storage.py`** holds the file-repository logic used by the
  Documentation and Inspection Reports tabs (saving, listing, and deleting
  uploaded files).

Keeping these separate makes the code easier to read and is a common
pattern as apps grow beyond a single script.
