# ==========================================
# ANUJ'S VERIFICATION CHECK: SEGMENTS (6 vs 8) & DAILY ORDERS
# ==========================================

# 1. Exact Business Segment Counts (Raw vs Clean)
print("=== 1. BUSINESS SEGMENT COUNTS ===")
print(f"Raw   -> Distinct Segment Descriptions : {df_raw['Business Segment Description'].nunique(dropna=True)} | Distinct Segment Codes: {df_raw['Business Segment Value'].nunique(dropna=True)}")
print(f"Clean -> Distinct Segment Descriptions : {df_clean['Business Segment Description'].nunique(dropna=True)} | Distinct Segment Codes: {df_clean['Business Segment Value'].nunique(dropna=True)}")

# Full 8-segment overview (Raw & Clean + 2025 presence)
seg_all = (
    df_raw.dropna(subset=["Business Segment Description"])
    .groupby(["Business Segment Value", "Business Segment Description"], as_index=False)
    .agg(
        Raw_Records=("Quantity", "size"),
        Raw_Pos_Records=("Quantity", lambda s: int((s > 0).sum())),
        Raw_Total_Qty=("Quantity", "sum"),
        Raw_2025_Records=("Year", lambda s: int((s == 2025).sum())),
        Raw_2025_Pos_Records=("Quantity", lambda s: int(((df_raw.loc[s.index, "Year"] == 2025) & (s > 0)).sum())),
        Raw_2025_Qty=("Quantity", lambda s: s[df_raw.loc[s.index, "Year"] == 2025].sum()),
        Regions=("Region Id", lambda s: ", ".join(sorted(s.dropna().unique()))),
        Distinct_Parts=("Part Name", "nunique"),
    )
    .sort_values("Raw_Records", ascending=False)
    .reset_index(drop=True)
)
display(seg_all)

# 2. Deep-Dive on Polymer Solutions & Coatings & Adhesives (by Region & Year)
target_mask_raw = df_raw["Business Segment Description"].str.contains("polymer|coating", case=False, na=False)
target_mask_clean = df_clean["Business Segment Description"].str.contains("polymer|coating", case=False, na=False)

print("=== 2. POLYMER SOLUTIONS & COATINGS & ADHESIVES — REGION & 2025 BREAKDOWN ===")
seg_reg_detail = (
    df_raw[target_mask_raw]
    .groupby(["Business Segment Description", "Region Id"], dropna=False, as_index=False)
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
)
display(seg_reg_detail)

# 3. Maximum Orders per Day & Avg Orders per Day (Raw vs Clean)
daily_raw = df_raw.groupby("Date").size()
daily_clean = df_clean.groupby("Date").size()

daily_pos_raw = df_raw[df_raw["Quantity"] > 0].groupby("Date").size()
daily_pos_clean = df_clean[df_clean["Quantity"] > 0].groupby("Date").size()

cal_days_raw = (df_raw["Date"].max() - df_raw["Date"].min()).days + 1
cal_days_clean = (df_clean["Date"].max() - df_clean["Date"].min()).days + 1

daily_summary = pd.DataFrame([
    {
        "Metric Basis": "All Transaction Rows (Raw)",
        "Max Orders / Day": f"{daily_raw.max():,} (on {daily_raw.idxmax():%Y-%m-%d})",
        "Avg Orders / Active Day": f"{daily_raw.mean():,.1f} ({len(daily_raw):,} active days)",
        "Avg Orders / Calendar Day": f"{len(df_raw) / cal_days_raw:,.1f} ({cal_days_raw:,} days)",
    },
    {
        "Metric Basis": "All Transaction Rows (Clean)",
        "Max Orders / Day": f"{daily_clean.max():,} (on {daily_clean.idxmax():%Y-%m-%d})",
        "Avg Orders / Active Day": f"{daily_clean.mean():,.1f} ({len(daily_clean):,} active days)",
        "Avg Orders / Calendar Day": f"{len(df_clean) / cal_days_clean:,.1f} ({cal_days_clean:,} days)",
    },
    {
        "Metric Basis": "Positive Demand Rows Only (Clean, Qty > 0)",
        "Max Orders / Day": f"{daily_pos_clean.max():,} (on {daily_pos_clean.idxmax():%Y-%m-%d})",
        "Avg Orders / Active Day": f"{daily_pos_clean.mean():,.1f} ({len(daily_pos_clean):,} active days)",
        "Avg Orders / Calendar Day": f"{len(df_clean[df_clean['Quantity'] > 0]) / cal_days_clean:,.1f} ({cal_days_clean:,} days)",
    },
])
print("=== 3. MAXIMUM & AVERAGE ORDERS PER DAY ===")
display(daily_summary)

# 4. Auto-formatted Teams Reply
print("\n" + "=" * 70)
print("READY-TO-PASTE TEAMS REPLY FOR ANUJ:")
print("=" * 70)
print(f"Hi Anuj, confirmed the numbers:\n")
print(f"1. Business Segments: There are {df_clean['Business Segment Description'].nunique()} distinct business segments in total (6 major segments + Polymer Solutions & Coatings & Adhesives).")
for _, r in seg_reg_detail.iterrows():
    has_25 = f"Yes ({int(r['Records_2025']):,} records, {int(r['Pos_Records_2025']):,} positive, Qty: {r['Qty_2025']:,.0f})" if r["Records_2025"] > 0 else "No (0 records in 2025)"
    print(f"   • {r['Business Segment Description']} | Region: {r['Region Id']} | Overall Records: {int(r['Raw_Records']):,} (Clean: {int(r['Clean_Records']):,}) | 2025: {has_25}")
print(f"\n2. Daily Orders (Clean Data):")
print(f"   • Maximum orders per day: {daily_clean.max():,} (on {daily_clean.idxmax():%Y-%m-%d})")
print(f"   • Avg orders per day: {daily_clean.mean():,.1f} per active order day ({len(df_clean) / cal_days_clean:,.1f} per calendar day)")
print("=" * 70)
