# ==========================================
# UPDATED SLIDE 10: BULK SUFFICIENCY (LEFT) & INACTIVE PARTS BY SEGMENT (RIGHT) — 6 SEGMENTS
# ==========================================
NAVY = "#1B365D"
TEAL = "#2A9D8F"
BLUE = "#3B7EA1"
ORANGE = "#E76F51"
SLATE = "#6C757D"
YEARS = [2022, 2023, 2024, 2025]
OUT_DIR = "ClariCast_PPT_Assets"
os.makedirs(OUT_DIR, exist_ok=True)

EXCLUDED_SEGMENTS = {"polymer solutions", "coatings & adhesives", "coatings and adhesives"}

# Rebuild df_clean (4 cleaning rules + excluding Polymer Solutions & Coatings & Adhesives)
df_clean = df_raw.copy()
df_clean["Quantity"] = df_clean["Quantity"].clip(lower=0)
df_clean = df_clean[
    df_clean["Business Segment Description"].notna()
    & (~df_clean["Business Segment Description"].str.strip().str.lower().isin(EXCLUDED_SEGMENTS))
    & (~df_clean["Part Name"].fillna("").str.startswith("9"))
    & df_clean["Bulk Value"].notna()
    & df_clean[["Date", "Quantity", "Part Name", "Region Id"]].notna().all(axis=1)
].copy()

# ------------------------------------------
# 1. LEFT PANEL DATA: BULK VALUE COVERAGE & SUFFICIENCY
# ------------------------------------------
def classify_bulk_sufficiency(df, group_cols):
    pos_df = df[df["Quantity"] > 0]
    all_ent = df.groupby(group_cols, as_index=False).agg(
        Total_Records=("Quantity", "size"),
        Total_Qty=("Quantity", "sum")
    )
    yr_recs = (
        pos_df.pivot_table(index=group_cols, columns="Year", values="Quantity", aggfunc="size", fill_value=0)
        .reindex(columns=YEARS, fill_value=0)
        .reset_index()
    )
    m = all_ent.merge(yr_recs, on=group_cols, how="left").fillna({y: 0 for y in YEARS})
    for y in YEARS:
        m[y] = m[y].astype(int)

    pos_2025 = m[2025]
    pos_prior = m[2022] + m[2023] + m[2024]

    conds = [
        (pos_2025 == 0) & (pos_prior == 0),                  # Zero-demand only across entire dataset
        (pos_2025 == 0) & (pos_prior > 0),                   # Inactive / Discontinued in 2025
        (pos_2025 > 0) & (pos_prior == 0) & (pos_2025 < 3),  # TRUE Data Insufficiency: 2025-only with <3 pos records
        (pos_2025 > 0) & (pos_prior == 0) & (pos_2025 >= 3), # 2025 New Launch with >=3 pos records
        (pos_2025 > 0) & (pos_prior > 0) & (pos_2025 < 3),   # Multi-Year Active (1-2 recs in 2025 -> Sufficient)
    ]
    labels = [
        "1. Zero-Demand Only (Never Active)",
        "2. Inactive in 2025 (No 2025 Demand)",
        "3. Insufficient History (2025-Only, <3 Pos Records)",
        "4. 2025 New Launch (>=3 Pos Records)",
        "5. Multi-Year Active (2023/24+25; 1-2 Recs in 25 - Sufficient)",
    ]
    m["Sufficiency_Status"] = np.select(
        conds, labels,
        default="6. Multi-Year Active (2023/24+25; >=3 Recs in 25 - Sufficient)"
    )
    return m

bulk_level_6 = classify_bulk_sufficiency(df_clean, ["Bulk Value"])
bulk_reg_6 = classify_bulk_sufficiency(df_clean, ["Bulk Value", "Region Id"])

df_s10_bulk_6 = (
    bulk_level_6.groupby("Sufficiency_Status", as_index=False)
    .agg(Bulk_Count=("Bulk Value", "count"), Total_Quantity=("Total_Qty", "sum"))
    .assign(
        Bulk_Share_Pct=lambda d: (d["Bulk_Count"] / len(bulk_level_6) * 100).round(2),
        Volume_Share_Pct=lambda d: (d["Total_Quantity"] / bulk_level_6["Total_Qty"].sum() * 100).round(2),
    )
    .sort_values("Sufficiency_Status")
    .reset_index(drop=True)
)

# ------------------------------------------
# 2. RIGHT PANEL DATA: ACTIVE VS. INACTIVE PARTS BY SEGMENT (6 SEGMENTS)
# ------------------------------------------
part_seg_25 = (
    df_clean.groupby(["Business Segment Description", "Part Name"], as_index=False)
    .agg(Qty_2025=("Quantity", lambda s: s[df_clean.loc[s.index, "Year"] == 2025].sum()))
)
part_seg_25["Is_Active_2025"] = part_seg_25["Qty_2025"] > 0

df_s10_inactive_seg_6 = (
    part_seg_25.groupby("Business Segment Description", as_index=False)
    .agg(
        Total_Distinct_Parts=("Part Name", "count"),
        Active_Parts_2025=("Is_Active_2025", "sum"),
        Inactive_Parts_2025=("Is_Active_2025", lambda s: (~s).sum()),
    )
    .assign(Inactive_Part_Pct=lambda d: (d["Inactive_Parts_2025"] / d["Total_Distinct_Parts"] * 100).round(2))
    .sort_values("Inactive_Parts_2025", ascending=False)
    .reset_index(drop=True)
)

print("--- UPDATED SLIDE 10A: BULK VALUE COVERAGE & SUFFICIENCY (6 SEGMENTS) ---")
display(df_s10_bulk_6)
print("\n--- UPDATED SLIDE 10B: ACTIVE VS. INACTIVE PARTS BY SEGMENT (6 SEGMENTS) ---")
display(df_s10_inactive_seg_6)

# ------------------------------------------
# 3. UPDATED SLIDE 10 CALLOUT CARDS (BOTTOM 4 BOXES)
# ------------------------------------------
part_yr = df_clean.pivot_table(index="Part Name", columns="Year", values="Quantity", aggfunc="sum", fill_value=0).reindex(columns=YEARS, fill_value=0)
bulk_yr = df_clean.pivot_table(index="Bulk Value", columns="Year", values="Quantity", aggfunc="sum", fill_value=0).reindex(columns=YEARS, fill_value=0)

p_inact_all = int((part_yr[2025] == 0).sum())
b_inact_all = int((bulk_yr[2025] == 0).sum())
b_inact_prior = int(((bulk_yr[2025] == 0) & ((bulk_yr[2022] + bulk_yr[2023] + bulk_yr[2024]) > 0)).sum())

bc_row = df_s10_inactive_seg_6[df_s10_inactive_seg_6["Business Segment Description"] == "Base Chemicals"].iloc[0]

part_reg_25 = (
    df_clean.groupby(["Region Id", "Part Name"], as_index=False)
    .agg(Qty_2025=("Quantity", lambda s: s[df_clean.loc[s.index, "Year"] == 2025].sum()))
)
top_reg_p = (
    part_reg_25.groupby("Region Id", as_index=False)
    .agg(Total_Parts=("Part Name", "count"), Inactive_Parts=("Qty_2025", lambda s: int((s == 0).sum())))
    .assign(Inactive_Pct=lambda d: (d["Inactive_Parts"] / d["Total_Parts"] * 100).round(1))
    .sort_values("Inactive_Parts", ascending=False)
    .iloc[0]
)

short_br_cnt = int((bulk_reg_6["Sufficiency_Status"] == "3. Insufficient History (2025-Only, <3 Pos Records)").sum())

print("\n" + "=" * 70)
print("UPDATED SLIDE 10 CALLOUT BOXES (6 SEGMENTS):")
print("=" * 70)
print(f"Box 1 | Parts Inactive in 2025 : {p_inact_all:,} ({p_inact_all / len(part_yr) * 100:.1f}%)")
print(f"Box 2 | Bulk Inactive in 2025  : {b_inact_all:,} ({b_inact_all / len(bulk_yr) * 100:.1f}%)  [or {b_inact_prior:,} ({b_inact_prior / len(bulk_yr) * 100:.1f}%) excl. never-active]")
print(f"Box 3 | Inactivity Hotspot     : Base Chemicals {int(bc_row['Inactive_Parts_2025']):,} ({bc_row['Inactive_Part_Pct']:.1f}%), Region {top_reg_p['Region Id']} {int(top_reg_p['Inactive_Parts']):,} ({top_reg_p['Inactive_Pct']:.1f}%)")
print(f"Box 4 | Short History Series   : {short_br_cnt:,} ({short_br_cnt / len(bulk_reg_6) * 100:.1f}%) Bulk × Region series")
print("=" * 70)

# ------------------------------------------
# 4. COMBINED TWO-PANEL CHART (LEFT: BULK SUFFICIENCY | RIGHT: SEGMENT INACTIVITY)
# ------------------------------------------
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 5.6))

# Left Panel: Bulk Value Portfolio Coverage & Sufficiency
b_plot = df_s10_bulk_6.iloc[::-1].reset_index(drop=True)
short_labels = [
    s.replace("1. ", "").replace("2. ", "").replace("3. ", "")
     .replace("4. ", "").replace("5. ", "").replace("6. ", "")
    for s in b_plot["Sufficiency_Status"]
]
s10_colors = [TEAL, BLUE, "#48CAE4", ORANGE, SLATE, "#ADB5BD"][:len(b_plot)][::-1]
bars1 = ax1.barh(short_labels, b_plot["Bulk_Count"], color=s10_colors, height=0.58)

ax1.set_title("Bulk Value Portfolio Coverage & Sufficiency", fontsize=12, fontweight="bold", color=NAVY, pad=10)
ax1.set_xlabel("Distinct Bulk Values", fontsize=9.5)
ax1.set_xlim(0, b_plot["Bulk_Count"].max() * 1.30)
ax1.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
ax1.grid(axis="x", linestyle="--", alpha=0.4)
ax1.grid(axis="y", visible=False)

for bar, (_, r) in zip(bars1, b_plot.iterrows()):
    ax1.text(
        bar.get_width(), bar.get_y() + bar.get_height() / 2,
        f" {int(r['Bulk_Count']):,} ({r['Bulk_Share_Pct']:.1f}%)",
        va="center", ha="left", fontsize=8.5, fontweight="bold", color="#222222"
    )

# Right Panel: Active vs. Inactive Parts by Business Segment (6 Segments)
seg_inact = df_s10_inactive_seg_6.iloc[::-1].reset_index(drop=True)
ys2 = np.arange(len(seg_inact))
ax2.barh(ys2, seg_inact["Active_Parts_2025"], color=TEAL, height=0.55, label="Active Parts (2025 Demand > 0)")
ax2.barh(ys2, seg_inact["Inactive_Parts_2025"], left=seg_inact["Active_Parts_2025"], color=ORANGE, height=0.55, label="Inactive Parts (0 Demand in 2025)")

ax2.set_yticks(ys2)
ax2.set_yticklabels(seg_inact["Business Segment Description"], fontsize=9.5, fontweight="bold")
ax2.set_xlim(0, seg_inact["Total_Distinct_Parts"].max() * 1.28)
ax2.xaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
ax2.set_title("Active vs. Inactive Parts by Business Segment", fontsize=12, fontweight="bold", color=NAVY, pad=10)
ax2.set_xlabel("Distinct Part Count", fontsize=9.5)
ax2.legend(loc="lower right", frameon=False, fontsize=8.5)
ax2.grid(axis="x", linestyle="--", alpha=0.4)
ax2.grid(axis="y", visible=False)

for idx_s, r in seg_inact.iterrows():
    ax2.text(
        r["Total_Distinct_Parts"] + seg_inact["Total_Distinct_Parts"].max() * 0.015, idx_s,
        f"{int(r['Inactive_Parts_2025']):,} inactive ({r['Inactive_Part_Pct']:.1f}%)",
        va="center", ha="left", fontsize=8.5, color=NAVY, fontweight="bold"
    )

sns.despine(top=True, right=True)
plt.tight_layout()

s10_6seg_png = os.path.join(OUT_DIR, "Slide10_Bulk_Sufficiency_and_Inactive_Segment_6Segs.png")
plt.savefig(s10_6seg_png, dpi=300)
plt.show()
print(f"Saved updated Slide 10 chart -> '{s10_6seg_png}'")
