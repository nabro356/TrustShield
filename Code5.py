# ==========================================
# 1. UNCLEAN (RAW) DATA: TOTAL RECORDS & UNIQUE BULK VALUES
# ==========================================
NAVY = "#1B365D"
TEAL = "#2A9D8F"
OUT_DIR = "ClariCast_PPT_Assets"
os.makedirs(OUT_DIR, exist_ok=True)

EXCLUDED_SEGMENTS = {"polymer solutions", "coatings & adhesives", "coatings and adhesives"}

# A. Full Unclean (Raw) Dataset
raw_total_records = len(df_raw)
raw_unique_bulks = df_raw["Bulk Value"].nunique(dropna=True)

# B. Unclean (Raw) Dataset Excluding Polymer Solutions & Coatings & Adhesives
# (Keeps negative/zero qty, blank segments, and '9*' parts untouched)
raw_excl_2seg_mask = df_raw["Business Segment Description"].fillna("").str.strip().str.lower().isin(EXCLUDED_SEGMENTS)
df_raw_6seg = df_raw[~raw_excl_2seg_mask].copy()
raw_6seg_records = len(df_raw_6seg)
raw_6seg_bulks = df_raw_6seg["Bulk Value"].nunique(dropna=True)

print("=" * 72)
print("UNCLEAN (RAW) DATA COUNTS")
print("=" * 72)
print(f"Full Raw Dataset (All Segments)      -> Total Records: {raw_total_records:,} | Unique Bulk Values: {raw_unique_bulks:,}")
print(f"Raw Dataset (Excl. Polymer/Coatings) -> Total Records: {raw_6seg_records:,} | Unique Bulk Values: {raw_6seg_bulks:,}")
print("=" * 72)

# ==========================================
# 2. COMBINED SLIDE 9 CHART: REGION (LEFT) & BUSINESS SEGMENT (RIGHT)
# ==========================================
# Ensure df_clean reflects the 4 cleaning rules + 6 active business segments
df_clean = df_raw.copy()
df_clean["Quantity"] = df_clean["Quantity"].clip(lower=0)
df_clean = df_clean[
    df_clean["Business Segment Description"].notna()
    & (~df_clean["Business Segment Description"].str.strip().str.lower().isin(EXCLUDED_SEGMENTS))
    & (~df_clean["Part Name"].fillna("").str.startswith("9"))
    & df_clean["Bulk Value"].notna()
    & df_clean[["Date", "Quantity", "Part Name", "Region Id"]].notna().all(axis=1)
].copy()

tot_qty = df_clean["Quantity"].sum()
tot_parts = df_clean["Part Name"].nunique()

# Region table (sorted by Quantity descending)
df_s9_reg = (
    df_clean.groupby("Region Id", as_index=False)
    .agg(Total_Quantity=("Quantity", "sum"), Distinct_Parts=("Part Name", "nunique"), Records=("Quantity", "size"))
    .assign(
        Quantity_Share_Pct=lambda d: (d["Total_Quantity"] / tot_qty * 100).round(2),
        Part_Share_Pct=lambda d: (d["Distinct_Parts"] / tot_parts * 100).round(2),
    )
    .sort_values("Total_Quantity", ascending=False)
    .reset_index(drop=True)
)

# Business Segment table (sorted by Quantity descending)
df_s9_seg = (
    df_clean.groupby("Business Segment Description", as_index=False)
    .agg(Total_Quantity=("Quantity", "sum"), Distinct_Parts=("Part Name", "nunique"), Records=("Quantity", "size"))
    .assign(
        Quantity_Share_Pct=lambda d: (d["Total_Quantity"] / tot_qty * 100).round(2),
        Part_Share_Pct=lambda d: (d["Distinct_Parts"] / tot_parts * 100).round(2),
    )
    .sort_values("Total_Quantity", ascending=False)
    .reset_index(drop=True)
)

print("\n--- Region Concentration (Clean, 6 Segments) ---")
display(df_s9_reg)
print("\n--- Business Segment Concentration (Clean, 6 Segments) ---")
display(df_s9_seg)

# Combined Side-by-Side Figure (Region on Left, Business Segment on Right)
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15.5, 5.5))

# Left Plot: Quantity Share % vs Part Share % by Region
xr = np.arange(len(df_s9_reg))
w = 0.36
r_b1 = ax1.bar(xr - w / 2, df_s9_reg["Quantity_Share_Pct"], width=w, color=NAVY, label="Quantity Share (%)")
r_b2 = ax1.bar(xr + w / 2, df_s9_reg["Part_Share_Pct"], width=w, color=TEAL, label="Part Share (%)")

ax1.set_xticks(xr)
ax1.set_xticklabels(df_s9_reg["Region Id"], fontsize=9.5, fontweight="bold")
ax1.yaxis.set_major_formatter(mtick.PercentFormatter())
ax1.set_ylim(0, max(df_s9_reg[["Quantity_Share_Pct", "Part_Share_Pct"]].max()) * 1.22)
ax1.set_title("Quantity Share vs. Part Share by Region", fontsize=12, fontweight="bold", color=NAVY, pad=10)
ax1.bar_label(r_b1, fmt="%.1f%%", padding=3, fontsize=8.5, fontweight="bold")
ax1.bar_label(r_b2, fmt="%.1f%%", padding=3, fontsize=8.5)
ax1.legend(frameon=False, fontsize=9, loc="upper right")
ax1.grid(axis="y", linestyle="--", alpha=0.4)
ax1.grid(axis="x", visible=False)

# Right Plot: Quantity Share % vs Part Share % by Business Segment
seg_rev = df_s9_seg.iloc[::-1].reset_index(drop=True)
ys = np.arange(len(seg_rev))
h = 0.36
s_b1 = ax2.barh(ys + h / 2, seg_rev["Quantity_Share_Pct"], height=h, color=NAVY, label="Quantity Share (%)")
s_b2 = ax2.barh(ys - h / 2, seg_rev["Part_Share_Pct"], height=h, color=TEAL, label="Part Share (%)")

ax2.set_yticks(ys)
ax2.set_yticklabels(seg_rev["Business Segment Description"], fontsize=9.5, fontweight="bold")
ax2.xaxis.set_major_formatter(mtick.PercentFormatter())
ax2.set_xlim(0, max(seg_rev[["Quantity_Share_Pct", "Part_Share_Pct"]].max()) * 1.24)
ax2.set_title("Quantity Share vs. Part Share by Business Segment", fontsize=12, fontweight="bold", color=NAVY, pad=10)
ax2.bar_label(s_b1, fmt="%.1f%%", padding=3, fontsize=8.5, fontweight="bold")
ax2.bar_label(s_b2, fmt="%.1f%%", padding=3, fontsize=8.5)
ax2.legend(loc="lower right", frameon=False, fontsize=9)
ax2.grid(axis="x", linestyle="--", alpha=0.4)
ax2.grid(axis="y", visible=False)

sns.despine(top=True, right=True)
plt.tight_layout()

combined_s9_png = os.path.join(OUT_DIR, "Slide9_Combined_Region_Segment_6Segs.png")
plt.savefig(combined_s9_png, dpi=300)
plt.show()
print(f"Saved combined chart -> '{combined_s9_png}'")
