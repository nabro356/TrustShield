# ==========================================
# 2. POLYMER SOLUTIONS & COATINGS & ADHESIVES — REGION, 2025 & PART NUMBERS
# ==========================================
target_mask_raw = df_raw["Business Segment Description"].str.contains("polymer|coating", case=False, na=False)

# 2A. Segment x Region Summary (with Distinct Part Count & Full Part Numbers List)
seg_reg_detail = (
    df_raw[target_mask_raw]
    .groupby(["Business Segment Description", "Region Id"], dropna=False, as_index=False)
    .agg(
        Distinct_Parts=("Part Name", "nunique"),
        Part_Numbers=("Part Name", lambda s: ", ".join(sorted(s.dropna().unique()))),
        Raw_Records=("Quantity", "size"),
        Clean_Records=("Quantity", lambda s: int(df_clean.index.isin(s.index).sum())),
        Pos_Records=("Quantity", lambda s: int((s > 0).sum())),
        Total_Qty=("Quantity", "sum"),
        Records_2025=("Year", lambda s: int((s == 2025).sum())),
        Pos_Records_2025=("Quantity", lambda s: int(((df_raw.loc[s.index, "Year"] == 2025) & (s > 0)).sum())),
        Qty_2025=("Quantity", lambda s: s[df_raw.loc[s.index, "Year"] == 2025].sum()),
        First_Date=("Date", "min"),
        Last_Date=("Date", "max"),
    )
)
print("=== 2A. SEGMENT × REGION SUMMARY (WITH PART NUMBERS) ===")
with pd.option_context("display.max_colwidth", None):
    display(seg_reg_detail)

# 2B. Part-Level Breakdown under Polymer Solutions & Coatings & Adhesives
seg_part_detail = (
    df_raw[target_mask_raw]
    .groupby(["Business Segment Description", "Region Id", "Part Name", "Part Description", "Bulk Value"], dropna=False, as_index=False)
    .agg(
        Raw_Records=("Quantity", "size"),
        Clean_Records=("Quantity", lambda s: int(df_clean.index.isin(s.index).sum())),
        Pos_Records=("Quantity", lambda s: int((s > 0).sum())),
        Total_Qty=("Quantity", "sum"),
        Records_2025=("Year", lambda s: int((s == 2025).sum())),
        Pos_Records_2025=("Quantity", lambda s: int(((df_raw.loc[s.index, "Year"] == 2025) & (s > 0)).sum())),
        Qty_2025=("Quantity", lambda s: s[df_raw.loc[s.index, "Year"] == 2025].sum()),
        First_Date=("Date", "min"),
        Last_Date=("Date", "max"),
    )
    .sort_values(["Business Segment Description", "Region Id", "Raw_Records"], ascending=[True, True, False])
    .reset_index(drop=True)
)
print("\n=== 2B. PART-LEVEL BREAKDOWN UNDER POLYMER SOLUTIONS & COATINGS & ADHESIVES ===")
display(seg_part_detail)

# Ready-to-paste Teams snippet with Part Numbers
print("\n" + "=" * 70)
print("UPDATED TEAMS REPLY SNIPPET (WITH PART NUMBERS):")
print("=" * 70)
for _, r in seg_reg_detail.iterrows():
    has_25 = (
        f"Yes ({int(r['Records_2025']):,} records, {int(r['Pos_Records_2025']):,} positive, Qty: {r['Qty_2025']:,.0f})"
        if r["Records_2025"] > 0 else "No (0 records in 2025)"
    )
    print(
        f"• {r['Business Segment Description']} | Region: {r['Region Id']} | "
        f"Overall Records: {int(r['Raw_Records']):,} (Clean: {int(r['Clean_Records']):,}) | "
        f"2025: {has_25} | Parts ({int(r['Distinct_Parts'])}): {r['Part_Numbers']}"
    )
print("=" * 70)
