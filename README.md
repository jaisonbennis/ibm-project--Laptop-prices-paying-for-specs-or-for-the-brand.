# 💻 Laptop Prices: Paying for Specs or for the Brand?

> **Exploratory Data Analysis — MCA 1st Year Project**
> St. Aloysius Deemed to be University (AIMIT), Mangalore

---

## 👤 Student Details

| Field | Details |
|---|---|
| **Name** | Jaison Bennis |
| **Roll No** | 26250141 |
| **Branch** | MCA – A |
| **Year** | 1st Year |
| **College** | St. Aloysius Deemed to be University Beeri Mangalore (AIMIT) |
| **Date** | 19 / 12 / 2026 |

---

## 📌 Project Overview

This project performs a full **Exploratory Data Analysis (EDA)** on a dataset of 1,303 laptop listings to answer the question:

> *Are laptop prices driven more by hardware specifications, or by brand identity?*

The analysis covers data loading, cleaning, statistical exploration, distribution analysis, correlation analysis, and KPI reporting — all computed in **Python** and displayed in a self-contained **HTML report**.

---

## 📊 Dataset

| Property | Value |
|---|---|
| **File** | `laptop_price.csv` |
| **Source** | [Kaggle — Laptop Price Dataset](https://www.kaggle.com/datasets/muhammetvarol/laptop-price) |
| **Rows** | 1,303 |
| **Columns** | 13 |
| **Target Variable** | `Price_euros` |

### Columns

| Column | Type | Description |
|---|---|---|
| `laptop_ID` | Unique ID | Unique identifier per record |
| `Company` | Categorical | Manufacturer brand |
| `Product` | Categorical | Model name |
| `TypeName` | Categorical | Category (Notebook, Gaming, Ultrabook, etc.) |
| `Inches` | Numerical | Screen diagonal size |
| `ScreenResolution` | Categorical | Display resolution and panel type |
| `Cpu` | Categorical | Processor model and speed |
| `Ram` | Categorical | RAM amount (text, e.g. "8GB") |
| `Memory` | Categorical | Storage type and size |
| `Gpu` | Categorical | Graphics card |
| `OpSys` | Categorical | Operating system |
| `Weight` | Categorical | Weight in kg (text, e.g. "1.37kg") |
| `Price_euros` | Numerical | Retail price in euros |

---

## 🗂️ Project Structure

```
MY PROJECT/
│
├── laptop_price.csv          # Raw dataset
│
├── analyze.py                # Main EDA script — charts + results.json
├── data_clean.py             # Data cleaning script
├── data_check.py             # Data quality audit
├── data_distribution.py      # Distribution charts (histograms + bar charts)
├── data_correlation.py       # Correlation charts (heatmap, scatter, boxplots)
├── data_kpi.py               # KPI computation
│
├── results.json              # Output from analyze.py
├── cleaning_summary.json     # Cleaning steps log
├── data_quality.json         # Data quality audit results
├── dist_stats.json           # Distribution statistics
├── corr_stats.json           # Correlation statistics
├── kpi_data.json             # KPI metrics
│
├── charts/                   # All generated chart images (PNG)
│   ├── 01_price_distribution.png
│   ├── 02_avg_price_by_brand.png
│   ├── ...
│   ├── dist_01_price.png
│   ├── dist_02_inches.png
│   ├── ...
│   ├── corr_01_heatmap.png
│   └── ...
│
└── report.html               # 📄 Final interactive HTML report
```

---

## 🚀 How to Run

### Prerequisites

- Python 3.10+ installed
- pip

### Step 1 — Install dependencies

```bash
pip install pandas matplotlib seaborn numpy scipy
```

### Step 2 — Run all analysis scripts

```bash
# Full EDA (charts + results.json)
python analyze.py

# Data quality check
python data_check.py

# Data cleaning
python data_clean.py

# Distribution charts
python data_distribution.py

# Correlation charts
python data_correlation.py

# KPI computation
python data_kpi.py
```

### Step 3 — Open the report

Simply double-click `report.html` or open it in any browser.
No server needed — it's fully self-contained.

---

## 📋 Analysis Sections

The HTML report contains the following sections:

| # | Section | Description |
|---|---|---|
| 1 | **About Data** | Dataset overview, preview table, column descriptions |
| 2 | **Data Cleaning** | Issues found, fixes applied, before/after comparisons |
| 3 | **Data Distribution** | Histograms + boxplots (numeric) · Bar charts (categorical) |
| 4 | **Data Correlation** | Heatmap, scatter plots, boxplots across all categories |
| 5 | **KPI Dashboard** | 35+ key metrics: price, brands, specs, market segments |
| + | **Legacy Sections** | Price stats, brand analysis, hardware specs, key findings |

---

## 🔑 Key Findings

- **RAM is the #1 price driver** — Pearson r = +0.743, R² = 0.552. Every +1 GB adds ~€102.
- **Laptop type matters more than brand** — Workstations avg €2,280 vs Notebooks avg €782.
- **Screen size ≠ price** — r = +0.068, explains <1% of price variation.
- **Mid-range dominates** — 51.3% of laptops are priced €601–€1,500.
- **Intel near-monopoly** — 95.2% of laptops use Intel CPUs.
- **SSD is now mainstream** — 70.4% of laptops use SSD (including SSD+HDD combos).
- **Razer is the priciest brand** (avg €3,346); Vero is the cheapest (avg €217).

---

## 🤖 AI Assist Feature

The report includes a built-in **AI chat assistant** (bottom-right of the page):

1. Get a **free Groq API key** at [console.groq.com](https://console.groq.com/keys)
2. Click **"AI Assist"** in the report
3. Paste your key and click **Connect**
4. Ask any question about the data, charts, or findings

The AI is pre-loaded with all analysis context and uses **LLaMA 3.3 70B** via Groq.
Your API key is never stored — it only lives in your browser session.

---

## 🛠️ Tech Stack

| Layer | Tools |
|---|---|
| **Language** | Python 3.12 |
| **Data Analysis** | pandas, numpy |
| **Visualisation** | matplotlib, seaborn |
| **Statistics** | scipy |
| **Report** | HTML5, CSS3, Vanilla JavaScript |
| **AI** | Groq API (LLaMA 3.3 70B) |

---

## 📸 Screenshots

> Open `report.html` in your browser to view the full interactive report with all charts.

---

## 📄 License

This project is submitted as an academic assignment for **MCA – St. Aloysius Deemed to be University (AIMIT), Mangalore**.

---

*Made with Python + IBM Bob*
