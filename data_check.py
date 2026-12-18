"""
Deep data quality audit for laptop_price.csv
Outputs: data_quality.json
"""
import json, re
import pandas as pd
import numpy as np

BASE = r"c:\Users\Jaison Bennis\OneDrive\Desktop\MY PROJECT"
df = pd.read_csv(BASE + r"\laptop_price.csv", encoding="latin-1")

report = {}

# ── 1. Shape ──────────────────────────────────────────────────────────────────
report["shape"] = {"rows": int(len(df)), "cols": int(len(df.columns))}

# ── 2. Missing values ─────────────────────────────────────────────────────────
missing = df.isnull().sum().to_dict()
report["missing"] = {k: int(v) for k, v in missing.items()}

# ── 3. Duplicates ─────────────────────────────────────────────────────────────
report["full_duplicates"] = int(df.duplicated().sum())
report["duplicate_ids"]   = int(df["laptop_ID"].duplicated().sum())

# ── 4. Data type issues ───────────────────────────────────────────────────────
# Ram should be numeric
ram_bad = df[~df["Ram"].str.match(r"^\d+GB$", na=False)]
report["ram_bad_format"] = len(ram_bad)
report["ram_bad_samples"] = ram_bad["Ram"].unique().tolist()[:5]

# Weight should be numeric kg
weight_bad = df[~df["Weight"].str.match(r"^\d+(\.\d+)?kg$", na=False)]
report["weight_bad_format"] = len(weight_bad)
report["weight_bad_samples"] = weight_bad["Weight"].unique().tolist()[:5]

# Inches should be numeric
df["Inches_num"] = pd.to_numeric(df["Inches"], errors="coerce")
report["inches_non_numeric"] = int(df["Inches_num"].isna().sum())

# Price should be numeric
df["Price_num"] = pd.to_numeric(df["Price_euros"], errors="coerce")
report["price_non_numeric"] = int(df["Price_num"].isna().sum())

# ── 5. Outliers (IQR) ─────────────────────────────────────────────────────────
price = df["Price_num"].dropna()
Q1, Q3 = price.quantile(0.25), price.quantile(0.75)
IQR = Q3 - Q1
price_outliers = df[(df["Price_num"] < Q1 - 1.5*IQR) | (df["Price_num"] > Q3 + 1.5*IQR)]
report["price_outliers_count"] = len(price_outliers)
report["price_outlier_range"]  = {
    "min": float(price_outliers["Price_num"].min()) if len(price_outliers) else 0,
    "max": float(price_outliers["Price_num"].max()) if len(price_outliers) else 0
}
report["price_iqr_bounds"] = {"lower": float(Q1 - 1.5*IQR), "upper": float(Q3 + 1.5*IQR)}

# ── 6. Inconsistent categories ───────────────────────────────────────────────
# OpSys variants that mean the same thing
os_variants = df["OpSys"].value_counts().to_dict()
report["os_variants"] = {str(k): int(v) for k, v in os_variants.items()}

# macOS vs Mac OS X
macos_variants = df[df["OpSys"].isin(["macOS", "Mac OS X"])]["OpSys"].value_counts().to_dict()
report["macos_inconsistency"] = {str(k): int(v) for k, v in macos_variants.items()}

# Windows 10 S vs Windows 10
win_variants = df[df["OpSys"].str.contains("Windows", na=False)]["OpSys"].value_counts().to_dict()
report["windows_inconsistency"] = {str(k): int(v) for k, v in win_variants.items()}

# ── 7. Screen resolution anomalies ───────────────────────────────────────────
def parse_res(s):
    m = re.search(r"(\d{3,4})x(\d{3,4})", str(s))
    if m: return int(m.group(1)), int(m.group(2))
    return None, None

df["res_w"], df["res_h"] = zip(*df["ScreenResolution"].apply(parse_res))
no_res = df[df["res_w"].isna()]
report["screen_res_unparseable"] = int(len(no_res))

# ── 8. Whitespace / case issues ───────────────────────────────────────────────
# Company names with leading/trailing spaces
space_company = df[df["Company"].str.strip() != df["Company"]]
report["company_whitespace"] = int(len(space_company))

# ── 9. Price zero or negative ─────────────────────────────────────────────────
price_zero_neg = df[df["Price_num"] <= 0]
report["price_zero_or_negative"] = int(len(price_zero_neg))

# ── 10. Extreme screen sizes ─────────────────────────────────────────────────
inch_bad = df[(df["Inches_num"] < 10) | (df["Inches_num"] > 20)]
report["screen_size_extremes"] = int(len(inch_bad))
report["screen_size_extreme_vals"] = df["Inches_num"].value_counts().sort_index().to_dict()
report["screen_size_extreme_vals"] = {str(k): int(v) for k, v in report["screen_size_extreme_vals"].items()}

# ── 11. Summary verdict ───────────────────────────────────────────────────────
issues = []
if report["full_duplicates"] > 0:        issues.append("duplicate_rows")
if report["duplicate_ids"] > 0:          issues.append("duplicate_ids")
if any(v > 0 for v in missing.values()): issues.append("missing_values")
if report["ram_bad_format"] > 0:         issues.append("ram_format")
if report["weight_bad_format"] > 0:      issues.append("weight_format")
if len(macos_variants) > 1:              issues.append("os_inconsistency_macos")
if len(win_variants) > 1:                issues.append("os_inconsistency_windows")
if report["company_whitespace"] > 0:     issues.append("whitespace")
if report["price_zero_or_negative"] > 0: issues.append("price_invalid")

report["issues_found"] = issues
report["issue_count"]  = len(issues)

with open(BASE + r"\data_quality.json", "w") as f:
    json.dump(report, f, indent=2)

print("Issues found:", issues)
print("Full report saved to data_quality.json")
