"""
KPI computation for laptop_price.csv
Outputs: kpi_data.json
"""
import json
import pandas as pd
import numpy as np

BASE = r"c:\Users\Jaison Bennis\OneDrive\Desktop\MY PROJECT"
df = pd.read_csv(BASE + r"\laptop_price.csv", encoding="latin-1")

# Clean
df["OpSys"]     = df["OpSys"].replace({"Mac OS X": "macOS", "Windows 10 S": "Windows 10"})
df["Ram_GB"]    = df["Ram"].str.replace("GB","",regex=False).astype(int)
df["Weight_kg"] = df["Weight"].str.replace("kg","",regex=False).astype(float)

def cpu_brand(s):
    if "Intel" in str(s): return "Intel"
    if "AMD"   in str(s): return "AMD"
    return "Other"
def gpu_brand(s):
    if "Intel"  in str(s): return "Intel"
    if "Nvidia" in str(s): return "Nvidia"
    if "AMD"    in str(s): return "AMD"
    return "Other"
def mem_type(s):
    s = str(s)
    if "SSD" in s and "HDD" in s: return "SSD+HDD"
    if "SSD"   in s: return "SSD"
    if "HDD"   in s: return "HDD"
    if "Flash" in s: return "Flash"
    if "eMMC"  in s: return "eMMC"
    return "Other"

df["CPU_Brand"]   = df["Cpu"].apply(cpu_brand)
df["GPU_Brand"]   = df["Gpu"].apply(gpu_brand)
df["Memory_Type"] = df["Memory"].apply(mem_type)

price = df["Price_euros"]
Q1, Q3 = price.quantile(.25), price.quantile(.75)
IQR    = Q3 - Q1
upper_fence = Q3 + 1.5 * IQR

# Budget / Mid / Premium segmentation
df["Segment"] = pd.cut(price,
    bins=[0, 600, 1500, 999999],
    labels=["Budget (≤€600)", "Mid-Range (€601–€1,500)", "Premium (>€1,500)"])

seg_counts = df["Segment"].value_counts()
seg_pct    = (seg_counts / len(df) * 100).round(1)

kpi = {
    # ── Dataset overview ──────────────────────────────────────────
    "total_laptops":        int(len(df)),
    "total_brands":         int(df["Company"].nunique()),
    "total_types":          int(df["TypeName"].nunique()),
    "total_os":             int(df["OpSys"].nunique()),

    # ── Price KPIs ───────────────────────────────────────────────
    "price_min":            float(price.min()),
    "price_max":            float(price.max()),
    "price_mean":           round(float(price.mean()), 2),
    "price_median":         round(float(price.median()), 2),
    "price_std":            round(float(price.std()), 2),
    "price_range":          round(float(price.max() - price.min()), 2),
    "price_q1":             float(Q1),
    "price_q3":             float(Q3),
    "price_iqr":            round(float(IQR), 2),
    "price_outliers":       int((price > upper_fence).sum()),
    "price_coeff_var":      round(float(price.std() / price.mean() * 100), 1),  # % variability

    # ── Segment breakdown ─────────────────────────────────────────
    "budget_count":         int(seg_counts.get("Budget (≤€600)", 0)),
    "mid_count":            int(seg_counts.get("Mid-Range (€601–€1,500)", 0)),
    "premium_count":        int(seg_counts.get("Premium (>€1,500)", 0)),
    "budget_pct":           float(seg_pct.get("Budget (≤€600)", 0)),
    "mid_pct":              float(seg_pct.get("Mid-Range (€601–€1,500)", 0)),
    "premium_pct":          float(seg_pct.get("Premium (>€1,500)", 0)),

    # ── Brand KPIs ───────────────────────────────────────────────
    "top_brand_volume":     str(df["Company"].value_counts().idxmax()),
    "top_brand_volume_n":   int(df["Company"].value_counts().max()),
    "most_expensive_brand": str(df.groupby("Company")["Price_euros"].mean().idxmax()),
    "most_expensive_brand_avg": round(float(df.groupby("Company")["Price_euros"].mean().max()), 2),
    "cheapest_brand":       str(df.groupby("Company")["Price_euros"].mean().idxmin()),
    "cheapest_brand_avg":   round(float(df.groupby("Company")["Price_euros"].mean().min()), 2),

    # ── Type KPIs ────────────────────────────────────────────────
    "top_type_volume":      str(df["TypeName"].value_counts().idxmax()),
    "top_type_volume_n":    int(df["TypeName"].value_counts().max()),
    "most_expensive_type":  str(df.groupby("TypeName")["Price_euros"].mean().idxmax()),
    "most_expensive_type_avg": round(float(df.groupby("TypeName")["Price_euros"].mean().max()), 2),

    # ── Spec KPIs ────────────────────────────────────────────────
    "most_common_ram":      str(df["Ram"].value_counts().idxmax()),
    "most_common_ram_pct":  round(float(df["Ram"].value_counts().max() / len(df) * 100), 1),
    "most_common_storage":  str(df["Memory_Type"].value_counts().idxmax()),
    "most_common_storage_pct": round(float(df["Memory_Type"].value_counts().max() / len(df) * 100), 1),
    "avg_ram_gb":           round(float(df["Ram_GB"].mean()), 1),
    "avg_weight_kg":        round(float(df["Weight_kg"].mean()), 2),
    "avg_screen_inches":    round(float(df["Inches"].mean()), 1),
    "intel_cpu_pct":        round(float((df["CPU_Brand"]=="Intel").sum() / len(df) * 100), 1),
    "nvidia_gpu_pct":       round(float((df["GPU_Brand"]=="Nvidia").sum() / len(df) * 100), 1),
    "ssd_pct":              round(float(df["Memory_Type"].isin(["SSD","SSD+HDD","Flash"]).sum() / len(df) * 100), 1),
    "win10_pct":            round(float((df["OpSys"]=="Windows 10").sum() / len(df) * 100), 1),

    # ── RAM vs Price insight ──────────────────────────────────────
    "ram_price_corr":       round(float(df[["Ram_GB","Price_euros"]].corr().iloc[0,1]), 3),
}

with open(BASE + r"\kpi_data.json", "w") as f:
    json.dump(kpi, f, indent=2)

print("KPI data saved to kpi_data.json")
for k, v in kpi.items():
    print(f"  {k}: {v}")
