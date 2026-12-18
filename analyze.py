"""
Laptop Price - Full Exploratory Data Analysis
Run: python analyze.py
Outputs: charts/ folder + results.json (read by report.html)
"""

import os, json, warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="muted")

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE   = os.path.dirname(os.path.abspath(__file__))
CSV    = os.path.join(BASE, "laptop_price.csv")
CHARTS = os.path.join(BASE, "charts")
os.makedirs(CHARTS, exist_ok=True)

def save(name):
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS, name), dpi=120, bbox_inches="tight")
    plt.close()

# ── 1. Load ────────────────────────────────────────────────────────────────────
df = pd.read_csv(CSV, encoding="latin-1")
print(f"Loaded {len(df)} rows × {len(df.columns)} columns")

# ── 2. Clean ──────────────────────────────────────────────────────────────────
# Ram: "8GB" → 8  (int)
df["Ram_GB"] = df["Ram"].str.replace("GB", "", regex=False).astype(int)

# Weight: "1.37kg" → 1.37  (float)
df["Weight_kg"] = df["Weight"].str.replace("kg", "", regex=False).astype(float)

# Screen inches to float
df["Inches"] = pd.to_numeric(df["Inches"], errors="coerce")

# Extract screen resolution width×height → pixel count
def parse_res(s):
    import re
    m = re.search(r"(\d{3,4})x(\d{3,4})", str(s))
    if m:
        return int(m.group(1)) * int(m.group(2))
    return np.nan

df["Pixels"] = df["ScreenResolution"].apply(parse_res)

# CPU brand
def cpu_brand(s):
    s = str(s)
    if "Intel" in s:   return "Intel"
    if "AMD"   in s:   return "AMD"
    if "Samsung" in s: return "Samsung"
    return "Other"

df["CPU_Brand"] = df["Cpu"].apply(cpu_brand)

# GPU brand
def gpu_brand(s):
    s = str(s)
    if "Intel"  in s: return "Intel"
    if "Nvidia" in s: return "Nvidia"
    if "AMD"    in s: return "AMD"
    return "Other"

df["GPU_Brand"] = df["Gpu"].apply(gpu_brand)

# Memory type
def mem_type(s):
    s = str(s)
    if "SSD" in s and "HDD" in s: return "SSD+HDD"
    if "SSD"   in s: return "SSD"
    if "HDD"   in s: return "HDD"
    if "Flash" in s: return "Flash"
    if "eMMC"  in s: return "eMMC"
    return "Other"

df["Memory_Type"] = df["Memory"].apply(mem_type)

# Clean OS
df["OS"] = df["OpSys"].replace({
    "Windows 10 S": "Windows 10",
    "Windows 10":   "Windows 10",
    "Windows 7":    "Windows 7",
    "macOS":        "macOS",
    "Mac OS X":     "macOS",
    "No OS":        "No OS",
    "Linux":        "Linux",
    "Chrome OS":    "Chrome OS",
    "Android":      "Android",
})

missing = int(df.isnull().sum().sum())
duplicates = int(df.duplicated().sum())
print(f"Missing values: {missing}  |  Duplicates: {duplicates}")
df.drop_duplicates(inplace=True)

# ── 3. Descriptive Statistics ─────────────────────────────────────────────────
price_stats = df["Price_euros"].describe().round(2).to_dict()

top_brands = (
    df.groupby("Company")["Price_euros"]
      .agg(["count", "mean", "median", "min", "max"])
      .round(2)
      .sort_values("count", ascending=False)
      .reset_index()
      .rename(columns={"count":"Units","mean":"Avg","median":"Median","min":"Min","max":"Max"})
)

type_stats = (
    df.groupby("TypeName")["Price_euros"]
      .agg(["count", "mean", "median"])
      .round(2)
      .sort_values("mean", ascending=False)
      .reset_index()
      .rename(columns={"count":"Units","mean":"Avg","median":"Median"})
)

# ── 4. Charts ─────────────────────────────────────────────────────────────────

# 4a. Price distribution
fig, ax = plt.subplots(figsize=(8, 4))
ax.hist(df["Price_euros"], bins=50, color="#3b82d4", edgecolor="white", linewidth=0.4)
ax.set_title("Price Distribution (€)", fontsize=13, fontweight="bold")
ax.set_xlabel("Price (€)")
ax.set_ylabel("Number of Laptops")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{int(x):,}"))
save("01_price_distribution.png")

# 4b. Avg price by brand (top 10)
top10 = top_brands.head(10)
fig, ax = plt.subplots(figsize=(9, 5))
bars = ax.barh(top10["Company"], top10["Avg"], color="#3b82d4")
ax.set_title("Average Price by Brand (Top 10)", fontsize=13, fontweight="bold")
ax.set_xlabel("Average Price (€)")
ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{int(x):,}"))
for bar, val in zip(bars, top10["Avg"]):
    ax.text(bar.get_width() + 20, bar.get_y() + bar.get_height()/2,
            f"€{val:,.0f}", va="center", fontsize=9)
save("02_avg_price_by_brand.png")

# 4c. Laptop count by brand
fig, ax = plt.subplots(figsize=(9, 5))
top_brands_sorted = top_brands.sort_values("Units", ascending=True).tail(12)
ax.barh(top_brands_sorted["Company"], top_brands_sorted["Units"], color="#7c5cd8")
ax.set_title("Number of Laptops by Brand", fontsize=13, fontweight="bold")
ax.set_xlabel("Count")
save("03_count_by_brand.png")

# 4d. Price by type (boxplot)
order = df.groupby("TypeName")["Price_euros"].median().sort_values(ascending=False).index
fig, ax = plt.subplots(figsize=(10, 5))
sns.boxplot(data=df, x="TypeName", y="Price_euros", order=order, ax=ax,
            palette="Blues_d", width=0.5)
ax.set_title("Price Distribution by Laptop Type", fontsize=13, fontweight="bold")
ax.set_xlabel("Laptop Type")
ax.set_ylabel("Price (€)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{int(x):,}"))
plt.xticks(rotation=15)
save("04_price_by_type.png")

# 4e. RAM distribution
ram_counts = df["Ram_GB"].value_counts().sort_index()
fig, ax = plt.subplots(figsize=(8, 4))
ax.bar(ram_counts.index.astype(str), ram_counts.values, color="#3b82d4", edgecolor="white")
ax.set_title("RAM Distribution", fontsize=13, fontweight="bold")
ax.set_xlabel("RAM (GB)")
ax.set_ylabel("Count")
save("05_ram_distribution.png")

# 4f. Memory type pie
mem_counts = df["Memory_Type"].value_counts()
fig, ax = plt.subplots(figsize=(6, 6))
ax.pie(mem_counts.values, labels=mem_counts.index, autopct="%1.1f%%",
       colors=sns.color_palette("Blues_d", len(mem_counts)), startangle=140)
ax.set_title("Storage Type Breakdown", fontsize=13, fontweight="bold")
save("06_memory_type.png")

# 4g. OS share pie
os_counts = df["OS"].value_counts()
fig, ax = plt.subplots(figsize=(6, 6))
ax.pie(os_counts.values, labels=os_counts.index, autopct="%1.1f%%",
       colors=sns.color_palette("muted", len(os_counts)), startangle=140)
ax.set_title("Operating System Share", fontsize=13, fontweight="bold")
save("07_os_share.png")

# 4h. Price vs RAM scatter
fig, ax = plt.subplots(figsize=(8, 5))
ax.scatter(df["Ram_GB"], df["Price_euros"], alpha=0.3, color="#3b82d4", s=20)
ax.set_title("Price vs RAM", fontsize=13, fontweight="bold")
ax.set_xlabel("RAM (GB)")
ax.set_ylabel("Price (€)")
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"€{int(x):,}"))
save("08_price_vs_ram.png")

# 4i. CPU brand share
cpu_counts = df["CPU_Brand"].value_counts()
fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(cpu_counts.index, cpu_counts.values,
       color=["#3b82d4","#7c5cd8","#f59e0b","#10b981"])
ax.set_title("CPU Brand Distribution", fontsize=13, fontweight="bold")
ax.set_ylabel("Count")
save("09_cpu_brand.png")

# 4j. GPU brand share
gpu_counts = df["GPU_Brand"].value_counts()
fig, ax = plt.subplots(figsize=(6, 4))
ax.bar(gpu_counts.index, gpu_counts.values,
       color=["#3b82d4","#f59e0b","#7c5cd8","#10b981"])
ax.set_title("GPU Brand Distribution", fontsize=13, fontweight="bold")
ax.set_ylabel("Count")
save("10_gpu_brand.png")

# ── 5. Save results.json (read by HTML page) ──────────────────────────────────
results = {
    "total_laptops":   int(len(df)),
    "total_brands":    int(df["Company"].nunique()),
    "missing_values":  missing,
    "duplicates":      duplicates,
    "price_stats":     price_stats,
    "top_brands":      top_brands.to_dict(orient="records"),
    "type_stats":      type_stats.to_dict(orient="records"),
    "ram_dist":        {str(k): int(v) for k, v in ram_counts.items()},
    "mem_type_dist":   {str(k): int(v) for k, v in mem_counts.items()},
    "os_dist":         {str(k): int(v) for k, v in os_counts.items()},
    "cpu_dist":        {str(k): int(v) for k, v in cpu_counts.items()},
    "gpu_dist":        {str(k): int(v) for k, v in gpu_counts.items()},
}

with open(os.path.join(BASE, "results.json"), "w") as f:
    json.dump(results, f, indent=2)

print("\nAnalysis complete!")
print(f"  Charts saved  -> charts/  ({len(os.listdir(CHARTS))} files)")
print(f"  Data saved    -> results.json")
print("\nOpen report.html in your browser to see all results.")
