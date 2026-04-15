# GSTrax - GST Compliance & Tax Filing Behavior Analysis System

A Django-based web application that analyzes GST filing behavior of Small and Medium Enterprises (SMEs) using Exploratory Data Analysis (EDA), anomaly detection, and visualization.

## Features

- **Filing Delay Analysis** — Identify on-time vs late filings, calculate average delay
- **Anomaly Detection** — Flag turnover mismatches between GSTR-1 and GSTR-3B, high delays
- **Correlation Analysis** — Turnover vs Tax Paid relationship
- **Sector & Region Comparison** — Compare compliance across sectors and regions
- **Interactive Dashboard** — Beautiful dark-themed UI with charts and insights

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Django (Python) |
| Data Processing | Pandas, NumPy |
| Visualization | Matplotlib |
| Frontend | HTML, CSS, JavaScript |
| Database | SQLite (default) |

## Project Structure

```
gst_analysis_project/
├── manage.py
├── generate_dataset.py
├── dataset/
│   └── sample_data_GSTR_1_3b_comparison.csv
├── gst_project/
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py
│   └── asgi.py
└── analysis/
    ├── views.py
    ├── urls.py
    ├── utils.py
    ├── apps.py
    ├── templates/
    │   └── dashboard.html
    └── static/
        └── charts/
```

## Setup & Run

```bash
# 1. Clone the repository
git clone https://github.com/sowmiyav2025cse-ux/fullstack.git
cd fullstack/gst_analysis_project

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install django pandas numpy matplotlib

# 4. Generate dataset
python generate_dataset.py

# 5. Run migrations
python manage.py migrate

# 6. Start server
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.

## Dashboard Preview

The dashboard displays:
- **KPI Cards** — Total records, average delay, late filing %, correlation, worst sector
- **Charts** — Delay distribution, filing status pie, sector tax bar, region delay, monthly trends
- **Key Insights** — Auto-generated text summaries for consultants
- **Anomaly Table** — Flagged high-risk filings with mismatch details

## SDG Alignment

- **SDG 8** — Decent Work and Economic Growth
- **SDG 16** — Peace, Justice and Strong Institutions

## License

This project is developed for academic/hackathon purposes.
