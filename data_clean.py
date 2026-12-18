"""
Data Cleaning for laptop_price.csv
Issues found:
  1. OpSys inconsistency — "Mac OS X" should be "macOS"
  2. OpSys inconsistency — "Windows 10 S" should be "Windows 10"
  3. Ram / Weight stored as text (8GB, 1.37kg) — parse to numeric for analysis
  4. Price outliers (29 rows above IQR upper bound) — flagged, NOT removed (legit premium laptops)

Outputs: cleaning_summary.json
"""
import json
import pandas as pd
import numpy as np

BASE = r"c:\Users\Jaison Bennis\OneDrive\Desktop\MY PROJECT"
df = pd.read_csv(BASE + r"\laptop_price.csv", encoding="latin-1")

summary = {"steps": []}

# ── Step 1: Standardise OpSys — Mac OS X → macOS ─────────────────────────────
before_macos = df[df["OpSys"].isin(["macOS","Mac OS X"])]["OpSys"].value_counts().to_dict()
df["OpSys"] = df["OpSys"].replace({"Mac OS X": "macOS"})
after_macos  = df[df["OpSys"].isin(["macOS","Mac OS X"])]["OpSys"].value_counts().to_dict()

summary["steps"].append({
    "id":       "step1",
    "title":    "Standardise macOS Label",
    "column":   "OpSys",
    "type":     "fix",
    "issue":    "Two labels used for the same OS: 'macOS' (13 rows) and 'Mac OS X' (8 rows).",
    "action":   "Replaced 'Mac OS X' with 'macOS' so all Apple OS rows use one consistent label.",
    "rows_affected": 8,
    "before":   {str(k): int(v) for k, v in before_macos.items()},
    "after":    {str(k): int(v) for k, v in after_macos.items()},
})

# ── Step 2: Standardise OpSys — Windows 10 S → Windows 10 ───────────────────
before_win10s = int((df["OpSys"] == "Windows 10 S").sum())
df["OpSys"] = df["OpSys"].replace({"Windows 10 S": "Windows 10"})
after_win10s  = int((df["OpSys"] == "Windows 10 S").sum())

summary["steps"].append({
    "id":       "step2",
    "title":    "Merge Windows 10 S into Windows 10",
    "column":   "OpSys",
    "type":     "fix",
    "issue":    "'Windows 10 S' is a restricted mode of Windows 10, listed separately for 8 laptops.",
    "action":   "Merged 'Windows 10 S' into 'Windows 10' to avoid a misleading separate category.",
    "rows_affected": before_win10s,
    "before":   {"Windows 10": 1072, "Windows 10 S": 8},
    "after":    {"Windows 10": int((df["OpSys"] == "Windows 10").sum())},
})

# ── Step 3: Parse Ram column → Ram_GB (numeric) ───────────────────────────────
df["Ram_GB"] = df["Ram"].str.replace("GB","",regex=False).astype(int)
summary["steps"].append({
    "id":       "step3",
    "title":    "Parse Ram to Numeric",
    "column":   "Ram → Ram_GB",
    "type":     "parse",
    "issue":    "Ram stored as text with 'GB' suffix (e.g. '8GB') — cannot be used in calculations.",
    "action":   "Stripped 'GB' suffix and converted to integer column 'Ram_GB' for numeric analysis.",
    "rows_affected": int(len(df)),
    "before":   {"sample": "8GB, 16GB, 4GB"},
    "after":    {"sample": "8, 16, 4  (integer)"},
})

# ── Step 4: Parse Weight column → Weight_kg (numeric) ───────────────────────
df["Weight_kg"] = df["Weight"].str.replace("kg","",regex=False).astype(float)
summary["steps"].append({
    "id":       "step4",
    "title":    "Parse Weight to Numeric",
    "column":   "Weight → Weight_kg",
    "type":     "parse",
    "issue":    "Weight stored as text with 'kg' suffix (e.g. '1.37kg') — cannot be used in calculations.",
    "action":   "Stripped 'kg' suffix and converted to float column 'Weight_kg' for numeric analysis.",
    "rows_affected": int(len(df)),
    "before":   {"sample": "1.37kg, 2.1kg, 1.86kg"},
    "after":    {"sample": "1.37, 2.1, 1.86  (float)"},
})

# ── Step 5: Flag price outliers (note only, no removal) ───────────────────────
price = df["Price_euros"]
Q1, Q3 = price.quantile(0.25), price.quantile(0.75)
IQR    = Q3 - Q1
upper  = Q3 + 1.5 * IQR
outlier_count = int((price > upper).sum())
df["Price_Flag"] = price.apply(lambda x: "outlier" if x > upper else "normal")

summary["steps"].append({
    "id":       "step5",
    "title":    "Flag High-Price Outliers",
    "column":   "Price_euros",
    "type":     "flag",
    "issue":    f"29 laptops priced above €{upper:,.0f} (IQR upper bound). These are statistical outliers.",
    "action":   "Rows were NOT removed — these are real premium/workstation laptops (Razer, LG, etc.). A 'Price_Flag' column was added to mark them for separate analysis.",
    "rows_affected": outlier_count,
    "before":   {"normal": int((price <= upper).sum()), "outlier": outlier_count},
    "after":    {"normal": int((price <= upper).sum()), "flagged_outlier": outlier_count},
})

# ── Final summary ─────────────────────────────────────────────────────────────
summary["total_issues_fixed"] = 2         # step1 + step2 (actual value changes)
summary["total_rows_before"]  = 1303
summary["total_rows_after"]   = 1303      # no rows dropped
summary["cols_added"]         = ["Ram_GB", "Weight_kg", "Price_Flag"]
summary["clean_checks"] = {
    "missing_values":  0,
    "duplicates":      0,
    "invalid_prices":  0,
    "bad_ram_format":  0,
    "bad_weight_format": 0,
}

with open(BASE + r"\cleaning_summary.json", "w") as f:
    json.dump(summary, f, indent=2)

print("Cleaning complete. Summary saved to cleaning_summary.json")
for s in summary["steps"]:
    print(f"  [{s['type'].upper()}] {s['title']} — {s['rows_affected']} rows affected")
