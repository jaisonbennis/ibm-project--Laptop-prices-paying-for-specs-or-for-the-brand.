"""
Distribution charts — histograms + boxplots for every column
Numeric    : Price_euros, Inches, Ram_GB, Weight_kg  → histogram + boxplot side-by-side
Categorical: Company, TypeName, OpSys, CPU_Brand, GPU_Brand, Memory_Type, Ram
           → horizontal bar chart with counts + percentages
Outputs    : charts/dist_*.png  +  dist_stats.json
"""
import os, json, re, warnings
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns

warnings.filterwarnings("ignore")
sns.set_theme(style="whitegrid", palette="muted")

BASE   = r"c:\Users\Jaison Bennis\OneDrive\Desktop\MY PROJECT"
CHARTS = os.path.join(BASE, "charts")
os.makedirs(CHARTS, exist_ok=True)

# ── Load + clean ──────────────────────────────────────────────────────────────
df = pd.read_csv(os.path.join(BASE, "laptop_price.csv"), encoding="latin-1")
df["OpSys"]     = df["OpSys"].replace({"Mac OS X": "macOS", "Windows 10 S": "Windows 10"})
df["Ram_GB"]    = df["Ram"].str.replace("GB", "", regex=False).astype(int)
df["Weight_kg"] = df["Weight"].str.replace("kg", "", regex=False).astype(float)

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

def save(name):
    plt.tight_layout()
    plt.savefig(os.path.join(CHARTS, name), dpi=130, bbox_inches="tight")
    plt.close("all")

stats = {}

# ════════════════════════════════════════════════════════════════════════════
# NUMERIC — histogram (left) + boxplot (right)
# ════════════════════════════════════════════════════════════════════════════
def num_fig(col, label, unit, color, fname, bins=40, fmt_euro=False):
    data = df[col].dropna()
    mean = float(data.mean())
    med  = float(data.median())
    std  = float(data.std())
    mn   = float(data.min())
    mx   = float(data.max())
    q1   = float(data.quantile(.25))
    q3   = float(data.quantile(.75))
    iqr  = q3 - q1
    skew = float(data.skew())
    n_out = int(((data < q1 - 1.5*iqr) | (data > q3 + 1.5*iqr)).sum())

    fig, axes = plt.subplots(1, 2, figsize=(12, 4.2),
                             gridspec_kw={"width_ratios": [2.4, 1]})

    # Histogram
    ax = axes[0]
    ax.hist(data, bins=bins, color=color, edgecolor="white", linewidth=0.3, alpha=0.88)
    ax.axvline(mean, color="#ef4444", linestyle="--", linewidth=1.5,
               label=f"Mean  {mean:,.2f}")
    ax.axvline(med,  color="#1d4ed8", linestyle=":",  linewidth=1.5,
               label=f"Median {med:,.2f}")
    ax.set_title(f"{label}  —  Histogram", fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel(f"{label} ({unit})" if unit else label, fontsize=10)
    ax.set_ylabel("Count", fontsize=10)
    if fmt_euro:
        ax.xaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"\u20ac{int(x):,}"))
    ax.legend(fontsize=9, framealpha=0.9)
    skew_lbl = "right-skewed" if skew > 0.5 else ("left-skewed" if skew < -0.5 else "approx. normal")
    ax.text(0.98, 0.97, f"Skewness: {skew:+.2f}  ({skew_lbl})",
            transform=ax.transAxes, fontsize=8.5, ha="right", va="top",
            bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#e5e7eb", alpha=0.9))

    # Boxplot
    ax2 = axes[1]
    bp = ax2.boxplot(data, vert=True, patch_artist=True, widths=0.52,
                     medianprops=dict(color="#1d4ed8", linewidth=2.2),
                     whiskerprops=dict(linewidth=1.2),
                     capprops=dict(linewidth=1.2),
                     flierprops=dict(marker="o", markersize=3,
                                     markerfacecolor=color, alpha=0.45,
                                     linestyle="none"))
    bp["boxes"][0].set_facecolor(color)
    bp["boxes"][0].set_alpha(0.55)
    ax2.set_title(f"{label}  —  Boxplot", fontsize=12, fontweight="bold", pad=10)
    ax2.set_ylabel(unit if unit else "", fontsize=10)
    ax2.set_xticks([])
    if fmt_euro:
        ax2.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"\u20ac{int(x):,}"))
    info = f"Q1 = {q1:,.2f}\nMedian = {med:,.2f}\nQ3 = {q3:,.2f}\nIQR = {iqr:,.2f}\nOutliers = {n_out}"
    ax2.text(0.97, 0.03, info, transform=ax2.transAxes, fontsize=8.2,
             ha="right", va="bottom",
             bbox=dict(boxstyle="round,pad=0.4", fc="white", ec="#e5e7eb", alpha=0.92))
    save(fname)
    return {"mean": round(mean,2), "median": round(med,2), "std": round(std,2),
            "min": round(mn,2), "max": round(mx,2),
            "q1": round(q1,2), "q3": round(q3,2),
            "skew": round(skew,3), "outliers": n_out}

stats["price"]  = num_fig("Price_euros", "Price",       "euros", BLUE,   "dist_01_price.png",  bins=50, fmt_euro=True)
stats["inches"] = num_fig("Inches",      "Screen Size",  "inches", PURPLE,"dist_02_inches.png", bins=18)
stats["ram_gb"] = num_fig("Ram_GB",      "RAM",          "GB",     GREEN, "dist_03_ram.png",    bins=14)
stats["weight"] = num_fig("Weight_kg",   "Weight",       "kg",     AMBER, "dist_04_weight.png", bins=35)

# ════════════════════════════════════════════════════════════════════════════
# CATEGORICAL — horizontal bar chart with count + %
# ════════════════════════════════════════════════════════════════════════════
def cat_fig(series, title, color, fname):
    vc    = series.value_counts()
    total = len(series)
    fig, ax = plt.subplots(figsize=(9, max(3.6, len(vc) * 0.5)))
    bars = ax.barh(vc.index[::-1], vc.values[::-1],
                   color=color, edgecolor="white", height=0.62, alpha=0.9)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.set_xlabel("Count", fontsize=10)
    ax.xaxis.set_major_formatter(mticker.FuncFormatter(lambda x,_: f"{int(x):,}"))
    for bar, val in zip(bars, vc.values[::-1]):
        pct = val / total * 100
        ax.text(bar.get_width() + total * 0.005,
                bar.get_y() + bar.get_height() / 2,
                f"{val:,}  ({pct:.1f}%)", va="center", fontsize=9)
    ax.set_xlim(0, vc.max() * 1.28)
    save(fname)
    return {str(k): int(v) for k, v in vc.items()}

stats["company"]     = cat_fig(df["Company"],     "Brand Distribution",            BLUE,   "dist_05_company.png")
stats["typename"]    = cat_fig(df["TypeName"],    "Laptop Type Distribution",       PURPLE, "dist_06_typename.png")
stats["opsys"]       = cat_fig(df["OpSys"],       "Operating System Distribution",  GREEN,  "dist_07_opsys.png")
stats["cpu_brand"]   = cat_fig(df["CPU_Brand"],   "CPU Brand Distribution",         AMBER,  "dist_08_cpu.png")
stats["gpu_brand"]   = cat_fig(df["GPU_Brand"],   "GPU Brand Distribution",         BLUE,   "dist_09_gpu.png")
stats["memory_type"] = cat_fig(df["Memory_Type"], "Storage Type Distribution",      PURPLE, "dist_10_memtype.png")
stats["ram_cat"]     = cat_fig(df["Ram"],          "RAM Category Distribution",     GREEN,  "dist_11_ram_cat.png")

# Save stats
with open(os.path.join(BASE, "dist_stats.json"), "w") as f:
    json.dump(stats, f, indent=2)

print("Done! Charts generated:")
for name in sorted(os.listdir(CHARTS)):
    if name.startswith("dist_"):
        print(f"  {name}")
