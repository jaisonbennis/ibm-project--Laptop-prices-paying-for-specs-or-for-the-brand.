"""
Correlation analysis for laptop_price.csv
Charts:
  1. Heatmap — numeric correlations (Price, Inches, Ram_GB, Weight_kg)
  2. Price vs Ram_GB  — scatter + regression line
  3. Price vs Inches  — scatter + regression line
  4. Price vs Weight  — scatter + regression line
  5. Price by TypeName — violin plot
  6. Price by Company (top 10) — box plot
  7. Price by OpSys    — box plot
  8. Price by CPU Brand — box plot
  9. Price by GPU Brand — box plot
 10. Price by Memory Type — box plot
 11. Ram_GB by TypeName — grouped bar
Outputs: charts/corr_*.png  +  corr_stats.json
"""
import os, json, warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
from scipy import stats as sp_stats

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="muted")

BASE   = r"c:\Users\Jaison Bennis\OneDrive\Desktop\MY PROJECT"
CHARTS = os.path.join(BASE, "charts")
os.makedirs(CHARTS, exist_ok=True)

# ── Load + clean ──────────────────────────────────────────────────────────────
df = pd.read_csv(os.path.join(BASE, "laptop_price.csv"), encoding="latin-1")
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

BLUE   = "#3b82d4"
PURPLE = "#7c5cd8"
GREEN  = "#22a06b"
AMBER  = "#f59e0b"
RED    = "#ef4444"

def save(name):
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS, name), dpi=130, bbox_inches="tight")
    plt.close("all")

def euro_fmt(ax, axis="y"):
    fmt = mticker.FuncFormatter(lambda x,_: f"\u20ac{int(x):,}")
    if axis == "y": ax.yaxis.set_major_formatter(fmt)
    else:           ax.xaxis.set_major_formatter(fmt)

stats = {}

# ── 1. Correlation heatmap ────────────────────────────────────────────────────
num_cols = ["Price_euros","Inches","Ram_GB","Weight_kg"]
corr = df[num_cols].corr().round(3)

fig, ax = plt.subplots(figsize=(6, 5))
mask = np.triu(np.ones_like(corr, dtype=bool), k=1)   # show full matrix
sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", center=0,
            linewidths=0.5, linecolor="#e5e7eb",
            square=True, ax=ax,
            annot_kws={"size": 11, "weight": "bold"},
            vmin=-1, vmax=1)
ax.set_title("Numeric Correlation Heatmap", fontsize=12, fontweight="bold", pad=12)
ax.set_xticklabels(ax.get_xticklabels(), rotation=20, ha="right", fontsize=10)
ax.set_yticklabels(ax.get_yticklabels(), rotation=0, fontsize=10)
save("corr_01_heatmap.png")
stats["heatmap"] = corr.to_dict()

# ── 2–4. Scatter + regression: Price vs numeric columns ──────────────────────
def scatter_reg(xcol, xlabel, color, fname, fmt_x_euro=False):
    x = df[xcol].values
    y = df["Price_euros"].values
    slope, intercept, r, p, se = sp_stats.linregress(x, y)
    r2 = r**2

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.scatter(x, y, alpha=0.25, color=color, s=18, edgecolors="none")
    xline = np.linspace(x.min(), x.max(), 300)
    ax.plot(xline, slope*xline + intercept, color=RED, linewidth=2,
            label=f"Regression line  (R² = {r2:.3f})")
    ax.set_title(f"Price vs {xlabel}", fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel(xlabel, fontsize=10)
    ax.set_ylabel("Price (\u20ac)", fontsize=10)
    euro_fmt(ax, "y")
    ax.legend(fontsize=9)
    ax.text(0.02, 0.97,
            f"Pearson r = {r:.3f}\np-value = {p:.2e}\nSlope = {slope:.2f}",
            transform=ax.transAxes, fontsize=8.5, va="top",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#e5e7eb", alpha=0.9))
    save(fname)
    return {"r": round(r,4), "r2": round(r2,4), "slope": round(slope,4),
            "intercept": round(intercept,4), "p_value": round(p,6)}

stats["price_vs_ram"]    = scatter_reg("Ram_GB",    "RAM (GB)",     GREEN,  "corr_02_price_vs_ram.png")
stats["price_vs_inches"] = scatter_reg("Inches",    "Screen Size (inches)", PURPLE, "corr_03_price_vs_inches.png")
stats["price_vs_weight"] = scatter_reg("Weight_kg", "Weight (kg)",  AMBER,  "corr_04_price_vs_weight.png")

# ── 5. Price by TypeName — violin ─────────────────────────────────────────────
order_type = df.groupby("TypeName")["Price_euros"].median().sort_values(ascending=False).index.tolist()
fig, ax = plt.subplots(figsize=(11, 5))
sns.violinplot(data=df, x="TypeName", y="Price_euros", order=order_type,
               palette="Blues", inner="box", ax=ax, cut=0)
ax.set_title("Price Distribution by Laptop Type", fontsize=12, fontweight="bold", pad=10)
ax.set_xlabel("Laptop Type", fontsize=10)
ax.set_ylabel("Price (\u20ac)", fontsize=10)
euro_fmt(ax, "y")
plt.xticks(rotation=15)
save("corr_05_price_by_type.png")

# mean price per type
stats["price_by_type"] = df.groupby("TypeName")["Price_euros"].agg(
    mean="mean", median="median").round(2).to_dict()

# ── 6. Price by Company (top 8 by count) — box ───────────────────────────────
top8 = df["Company"].value_counts().head(8).index.tolist()
df8  = df[df["Company"].isin(top8)]
order_co = df8.groupby("Company")["Price_euros"].median().sort_values(ascending=False).index.tolist()
fig, ax = plt.subplots(figsize=(11, 5))
sns.boxplot(data=df8, x="Company", y="Price_euros", order=order_co,
            palette="Set2", width=0.5, ax=ax,
            flierprops=dict(marker="o", markersize=3, alpha=0.4))
ax.set_title("Price Distribution by Brand (Top 8)", fontsize=12, fontweight="bold", pad=10)
ax.set_xlabel("Brand", fontsize=10)
ax.set_ylabel("Price (\u20ac)", fontsize=10)
euro_fmt(ax, "y")
save("corr_06_price_by_brand.png")

# ── 7. Price by OpSys — box ───────────────────────────────────────────────────
order_os = df.groupby("OpSys")["Price_euros"].median().sort_values(ascending=False).index.tolist()
fig, ax = plt.subplots(figsize=(10, 5))
sns.boxplot(data=df, x="OpSys", y="Price_euros", order=order_os,
            palette="Pastel1", width=0.5, ax=ax,
            flierprops=dict(marker="o", markersize=3, alpha=0.4))
ax.set_title("Price Distribution by Operating System", fontsize=12, fontweight="bold", pad=10)
ax.set_xlabel("Operating System", fontsize=10)
ax.set_ylabel("Price (\u20ac)", fontsize=10)
euro_fmt(ax, "y")
plt.xticks(rotation=15)
save("corr_07_price_by_os.png")

# ── 8. Price by CPU Brand — box ───────────────────────────────────────────────
order_cpu = df.groupby("CPU_Brand")["Price_euros"].median().sort_values(ascending=False).index.tolist()
fig, ax = plt.subplots(figsize=(7, 4.5))
sns.boxplot(data=df, x="CPU_Brand", y="Price_euros", order=order_cpu,
            palette=["#3b82d4","#f59e0b","#6b7280"], width=0.45, ax=ax,
            flierprops=dict(marker="o", markersize=3, alpha=0.4))
ax.set_title("Price by CPU Brand", fontsize=12, fontweight="bold", pad=10)
ax.set_xlabel("CPU Brand", fontsize=10)
ax.set_ylabel("Price (\u20ac)", fontsize=10)
euro_fmt(ax, "y")
save("corr_08_price_by_cpu.png")

# ── 9. Price by GPU Brand — box ───────────────────────────────────────────────
order_gpu = df.groupby("GPU_Brand")["Price_euros"].median().sort_values(ascending=False).index.tolist()
fig, ax = plt.subplots(figsize=(7, 4.5))
sns.boxplot(data=df, x="GPU_Brand", y="Price_euros", order=order_gpu,
            palette=["#7c5cd8","#3b82d4","#f59e0b","#6b7280"], width=0.45, ax=ax,
            flierprops=dict(marker="o", markersize=3, alpha=0.4))
ax.set_title("Price by GPU Brand", fontsize=12, fontweight="bold", pad=10)
ax.set_xlabel("GPU Brand", fontsize=10)
ax.set_ylabel("Price (\u20ac)", fontsize=10)
euro_fmt(ax, "y")
save("corr_09_price_by_gpu.png")

# ── 10. Price by Memory Type — box ───────────────────────────────────────────
order_mem = df.groupby("Memory_Type")["Price_euros"].median().sort_values(ascending=False).index.tolist()
fig, ax = plt.subplots(figsize=(9, 4.5))
sns.boxplot(data=df, x="Memory_Type", y="Price_euros", order=order_mem,
            palette="Blues_d", width=0.45, ax=ax,
            flierprops=dict(marker="o", markersize=3, alpha=0.4))
ax.set_title("Price by Storage Type", fontsize=12, fontweight="bold", pad=10)
ax.set_xlabel("Storage Type", fontsize=10)
ax.set_ylabel("Price (\u20ac)", fontsize=10)
euro_fmt(ax, "y")
save("corr_10_price_by_memtype.png")

# ── 11. Avg RAM by Laptop Type — grouped bar ─────────────────────────────────
ram_type = df.groupby("TypeName")["Ram_GB"].mean().sort_values(ascending=False)
fig, ax = plt.subplots(figsize=(9, 4.5))
bars = ax.bar(ram_type.index, ram_type.values, color=BLUE, edgecolor="white", width=0.6)
ax.set_title("Average RAM by Laptop Type", fontsize=12, fontweight="bold", pad=10)
ax.set_xlabel("Laptop Type", fontsize=10)
ax.set_ylabel("Avg RAM (GB)", fontsize=10)
for bar, val in zip(bars, ram_type.values):
    ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.1,
            f"{val:.1f} GB", ha="center", fontsize=9, fontweight="bold")
plt.xticks(rotation=15)
save("corr_11_ram_by_type.png")

# ── Save stats ────────────────────────────────────────────────────────────────
# encode numpy types
def to_py(o):
    if isinstance(o, dict): return {k: to_py(v) for k,v in o.items()}
    if isinstance(o, (np.floating, float)): return round(float(o),4)
    if isinstance(o, (np.integer, int)):    return int(o)
    return o

with open(os.path.join(BASE, "corr_stats.json"), "w") as f:
    json.dump(to_py(stats), f, indent=2)

print("Correlation charts done:")
for name in sorted(os.listdir(CHARTS)):
    if name.startswith("corr_"):
        print(f"  {name}")
