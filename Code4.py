
# ==========================================
# UPDATED METRICS & CHARTS (EXCLUDING POLYMER SOLUTIONS & COATINGS & ADHESIVES)
# ==========================================
EXCLUDED_SEGMENTS = {"polymer solutions", "coatings & adhesives", "coatings and adhesives"}

# Rebuild df_clean from df_raw with the 4 cleaning rules + excluding the 2 segments
df_clean_6seg = df_raw.copy()
df_clean_6seg["Quantity"] = df_clean_6seg["Quantity"].clip(lower=0)

base_mask = (
    df_clean_6seg["Business Segment Description"].notna()
    & (~df_clean_6seg["Part Name"].fillna("").str.startswith("9"))
    & df_clean_6seg["Bulk Value"].notna()
    & df_clean_6seg[["Date", "Quantity", "Part Name", "Region Id"]].notna().all(axis=1)
)
df_clean_prev = df_clean_6seg[base_mask].copy()

seg_excl_mask = df_clean_prev["Business Segment Description"].str.strip().str.lower().isin(EXCLUDED_SEGMENTS)
df_clean = df_clean_prev[~seg_excl_mask].copy()

print("=" * 72)
print("1. UPDATED KPI SUMMARY (EXCLUDING POLYMER SOLUTIONS & COATINGS & ADHESIVES)")
print("=" * 72)
print(f"Rows removed by dropping the 2 segments : {int(seg_excl_mask.sum()):,} (from {len(df_clean_prev):,} -> {len(df_clean):,})")
print(f"Updated Total Records (Clean)           : {len(df_clean):,}")
print(f"Updated Unique Bulk Values              : {df_clean['Bulk Value'].nunique():,}")
print(f"Updated Unique Part Numbers             : {df_clean['Part Name'].nunique():,}")
print(f"Updated Unique Part Sites               : {df_clean['Part Site'].nunique():,}")
print(f"Updated Unique Business Segments        : {df_clean['Business Segment Description'].nunique():,}")
print(f"Updated Unique Regions                  : {df_clean['Region Id'].nunique():,}")
print(f"Updated Part × Region Series            : {len(df_clean[['Part Name', 'Region Id']].drop_duplicates()):,}")
print(f"Updated Bulk × Region Series            : {len(df_clean[['Bulk Value', 'Region Id']].drop_duplicates()):,}")

# ==========================================
# 2. UPDATED MONTHLY GRAIN CONSOLIDATION COUNTS
# ==========================================
m_part_reg_seg = len(df_clean.drop_duplicates(["YearMonth", "Part Name", "Region Id", "Business Segment Description"]))
m_bulk_reg_seg = len(df_clean.drop_duplicates(["YearMonth", "Bulk Value", "Region Id", "Business Segment Description"]))
m_part_reg = len(df_clean.drop_duplicates(["YearMonth", "Part Name", "Region Id"]))
m_bulk_reg = len(df_clean.drop_duplicates(["YearMonth", "Bulk Value", "Region Id"]))

df_monthly_grains = pd.DataFrame([
    {"Monthly Grain Level": "Month × Part × Region × Segment", "Unique Monthly Records": m_part_reg_seg},
    {"Monthly Grain Level": "Month × Bulk × Region × Segment", "Unique Monthly Records": m_bulk_reg_seg},
    {"Monthly Grain Level": "Month × Part × Region", "Unique Monthly Records": m_part_reg},
    {"Monthly Grain Level": "Month × Bulk × Region", "Unique Monthly Records": m_bulk_reg},
])
print("\n=== 2. MONTHLY GRAIN RECORD COUNTS (6 SEGMENTS) ===")
display(df_monthly_grains)

# ==========================================
# 3. BULK SPAN SITES & REGIONS (SLIDE 8 CALLOUT CARD)
# ==========================================
def span_stats(df, src, tgt):
    sub = df[[src, tgt]].dropna().drop_duplicates()
    cnts = sub.groupby(src)[tgt].nunique()
    tot = int(len(cnts))
    multi = int((cnts > 1).sum())
    max_v = int(cnts.max()) if tot > 0 else 0
    return tot, multi, round(multi / tot * 100, 1) if tot else 0.0, max_v, cnts

b_tot, b_multi_site, b_site_pct, b_site_max, b_site_cnts = span_stats(df_clean, "Bulk Value", "Part Site")
_, b_multi_reg, b_reg_pct, b_reg_max, b_reg_cnts = span_stats(df_clean, "Bulk Value", "Region Id")
_, b_multi_seg, b_seg_pct, b_seg_max, _ = span_stats(df_clean, "Bulk Value", "Business Segment Description")
p_tot, p_multi_site, p_site_pct, p_site_max, _ = span_stats(df_clean, "Part Name", "Part Site")
_, p_multi_reg, p_reg_pct, p_reg_max, _ = span_stats(df_clean, "Part Name", "Region Id")
_, p_multi_seg, p_seg_pct, p_seg_max, _ = span_stats(df_clean, "Part Name", "Business Segment Description")

# Combined: Bulk codes spanning >1 site OR >1 region
b_site_or_reg = int(((b_site_cnts > 1) | (b_reg_cnts > 1)).sum())

df_span_updated = pd.DataFrame([
    {"Relationship": "Bulk Value -> Part Site", "Total Distinct": b_tot, "Multi-Target (>1)": b_multi_site, "Multi %": b_site_pct, "Max Targets": b_site_max},
    {"Relationship": "Bulk Value -> Region Id", "Total Distinct": b_tot, "Multi-Target (>1)": b_multi_reg, "Multi %": b_reg_pct, "Max Targets": b_reg_max},
    {"Relationship": "Bulk Value -> Business Segment", "Total Distinct": b_tot, "Multi-Target (>1)": b_multi_seg, "Multi %": b_seg_pct, "Max Targets": b_seg_max},
    {"Relationship": "Part Name -> Part Site", "Total Distinct": p_tot, "Multi-Target (>1)": p_multi_site, "Multi %": p_site_pct, "Max Targets": p_site_max},
    {"Relationship": "Part Name -> Region Id", "Total Distinct": p_tot, "Multi-Target (>1)": p_multi_reg, "Multi %": p_reg_pct, "Max Targets": p_reg_max},
    {"Relationship": "Part Name -> Business Segment", "Total Distinct": p_tot, "Multi-Target (>1)": p_multi_seg, "Multi %": p_seg_pct, "Max Targets": p_seg_max},
])
print("\n=== 3. UPDATED HIERARCHY SPAN SUMMARY (6 SEGMENTS) ===")
display(df_span_updated)

print("\n--- SLIDE 8 COPY-PASTE (BULK SPAN SITES & REGIONS) ---")
print(f"• Bulk in multiple sites   : {b_multi_site:,} of {b_tot:,} ({b_site_pct:.1f}%, max {b_site_max} sites)")
print(f"• Bulk in multiple regions : {b_multi_reg:,} of {b_tot:,} ({b_reg_pct:.1f}%, max {b_reg_max} regions)")
print(f"• Bulk in >1 site OR region: {b_site_or_reg:,} of {b_tot:,} ({b_site_or_reg / b_tot * 100:.1f}%)")

# ==========================================
# 4. CHART 1: MONTHLY DEMAND TREND BY BUSINESS SEGMENT (6 SEGMENTS)
# ==========================================
all_ym = pd.period_range(df_clean["YearMonth"].min(), df_clean["YearMonth"].max(), freq="M")
ym_labels = [str(p) for p in all_ym]
x_idx = np.arange(len(all_ym))

seg_order = (
    df_clean.groupby("Business Segment Description")["Quantity"]
    .sum()
    .sort_values(ascending=False)
    .index.tolist()
)
seg_monthly = (
    df_clean.pivot_table(
        index="YearMonth", columns="Business Segment Description",
        values="Quantity", aggfunc="sum", fill_value=0
    )
    .reindex(index=all_ym, columns=seg_order, fill_value=0)
)

fig, ax = plt.subplots(figsize=(13.5, 5.5))
seg_colors = [NAVY, TEAL, ORANGE, BLUE, AMBER, SLATE]
markers = ["o", "s", "^", "D", "v", "P"]

for i, seg in enumerate(seg_order):
    ax.plot(
        x_idx, seg_monthly[seg].values,
        label=seg, color=seg_colors[i % len(seg_colors)],
        marker=markers[i % len(markers)], markersize=4.8, linewidth=2.1
    )

ax.set_xticks(x_idx)
ax.set_xticklabels(ym_labels, rotation=65, ha="right", fontsize=8.5)
ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
ax.set_ylim(0, seg_monthly.values.max() * 1.15)
ax.set_title("Monthly Demand Trend by Business Segment (Oct 2022 – Dec 2025)", fontsize=13, fontweight="bold", color=NAVY, pad=12)
ax.set_ylabel("Total Quantity", fontsize=10)
ax.legend(title="Business Segment", bbox_to_anchor=(1.01, 1), loc="upper left", frameon=False, fontsize=9.5, title_fontsize=10)
ax.grid(axis="y", linestyle="--", alpha=0.4)
ax.grid(axis="x", visible=False)
sns.despine(top=True, right=True)

plt.tight_layout()
s6_seg_new_png = os.path.join(OUT_DIR, "Slide6_Monthly_Demand_By_Segment_6Segs.png")
plt.savefig(s6_seg_new_png, dpi=300, bbox_inches="tight")
plt.show()

# ==========================================
# 5. CHART 2: QUANTITY SHARE VS. PART SHARE BY BUSINESS SEGMENT (6 SEGMENTS)
# ==========================================
tot_qty_6 = df_clean["Quantity"].sum()
tot_parts_6 = df_clean["Part Name"].nunique()

df_s9_seg_6 = (
    df_clean.groupby("Business Segment Description", as_index=False)
    .agg(Total_Quantity=("Quantity", "sum"), Distinct_Parts=("Part Name", "nunique"), Records=("Quantity", "size"))
    .assign(
        Quantity_Share_Pct=lambda d: (d["Total_Quantity"] / tot_qty_6 * 100).round(2),
        Part_Share_Pct=lambda d: (d["Distinct_Parts"] / tot_parts_6 * 100).round(2),
    )
    .sort_values("Total_Quantity", ascending=False)
    .reset_index(drop=True)
)
print("\n=== 5. UPDATED BUSINESS SEGMENT CONCENTRATION TABLE (6 SEGMENTS) ===")
display(df_s9_seg_6)

seg_rev = df_s9_seg_6.iloc[::-1].reset_index(drop=True)
ys = np.arange(len(seg_rev))
h = 0.36

fig, ax = plt.subplots(figsize=(10.5, 5.2))
b_qty = ax.barh(ys + h / 2, seg_rev["Quantity_Share_Pct"], height=h, color=NAVY, label="Quantity Share (%)")
b_prt = ax.barh(ys - h / 2, seg_rev["Part_Share_Pct"], height=h, color=TEAL, label="Part Share (%)")

ax.set_yticks(ys)
ax.set_yticklabels(seg_rev["Business Segment Description"], fontsize=9.5, fontweight="bold")
ax.xaxis.set_major_formatter(mtick.PercentFormatter())
ax.set_xlim(0, max(seg_rev[["Quantity_Share_Pct", "Part_Share_Pct"]].max()) * 1.22)
ax.set_title("Quantity Share vs. Part Share by Business Segment", fontsize=12.5, fontweight="bold", color=NAVY, pad=12)
ax.bar_label(b_qty, fmt="%.1f%%", padding=3, fontsize=8.5, fontweight="bold")
ax.bar_label(b_prt, fmt="%.1f%%", padding=3, fontsize=8.5)
ax.legend(loc="lower right", frameon=False, fontsize=9.5)
ax.grid(axis="x", linestyle="--", alpha=0.4)
ax.grid(axis="y", visible=False)
sns.despine(top=True, right=True)

plt.tight_layout()
s9_seg_new_png = os.path.join(OUT_DIR, "Slide9_Segment_Concentration_6Segs.png")
plt.savefig(s9_seg_new_png, dpi=300)
plt.show()

print(f"\nSaved updated charts -> '{s6_seg_new_png}' & '{s9_seg_new_png}'")
