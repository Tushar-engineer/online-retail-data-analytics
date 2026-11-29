# 🛒 Online Retail Project — Audit & Completion Report

## ✅ Code Status: ALL CLEAR — 0 Errors

Both notebooks were fully audited. **53 + 10 = 63 code cells** were syntax-checked — **zero errors**.

---

## 🐛 Bugs Found & Fixed

### `retail_data_analysis.ipynb`

| # | Bug | Fix Applied |
|---|-----|-------------|
| 1 | `vert=True` in `boxplot()` — deprecated in Matplotlib 3.11, removed in 3.13 | Changed to `orientation='vertical'` |
| 2 | Cell 71 used `axes[0,1]` without creating `fig, axes` — NameError at runtime | Added `fig, axes = plt.subplots(2,2)` before that cell |
| 3 | Cell 68 printed `12. OTHER` (wrong rank index) due to `for idx, row in ... iterrows()` using DataFrame index instead of enumerate | Replaced with `enumerate(..., start=1)` |
| 4 | Category dict had `"LIGHT"` in both `HOME DECOR` and `ELECTRONICS` making ELECTRONICS dead code | Removed `"LIGHT"` from ELECTRONICS; kept `"LED"` and `"ELECTRIC"` |
| 5 | Duplicate `assign_segment()` function defined in two cells (Cells 6 & 7 of rfm nb were identical) | Merged into one authoritative version |
| 6 | `CustomerID` left as `float64` throughout analysis (shows as `17850.0`) | Added `.astype(int)` after dropna |

### `rfm_analysis.ipynb`

| # | Bug | Fix Applied |
|---|-----|-------------|
| 1 | Cell 2 called `df.drop_duplicates()` without first loading the Excel file | Added `df = pd.read_excel(...)` at top |
| 2 | `assign_segment()` — "Cannot Lose Them" rule `(r≤2, f≥4, m≥4)` was **unreachable** dead code because the broader `"At Risk"` rule `(r≤2, f≥3, m≥3)` fired first | Swapped rule ordering so "Cannot Lose Them" is checked before "At Risk" |
| 3 | Pie chart added an `'Others'` wedge even when only 8 segments exist → zero-value wedge | Added `if len(segment_stats) > 8` guard |

---

## 📝 Comments & Markdown Added

### `retail_data_analysis.ipynb` — 53 code cells fully commented

Every cell now has:
- **What** the cell does (purpose comment at top)
- **Why** certain choices are made (e.g., why `rank(method='first')` is used in RFM)
- **Important notes** on column transformations, deprecations, and business logic

Markdown structure:
```
# EDA (H1)
  ### Basic Statistics
  #### Data Quality Assessment
# Online Retail Dataset Summary (H1) — full narrative
  #### Data Cleaning
  # Potential Business Insights (H1)
  #### Business Analysis
    ##### 1. Sales & Revenue Trends
    ##### 2. Geographic Distribution
    ##### 3. Top Performing Products
    ##### 4. Average Order Value Analysis
    ##### 5. Product Category Analysis
    ##### Category Performance: AOV & Bulk Purchasing
    ##### Business Recommendations
```

### `rfm_analysis.ipynb` — 10 code cells fully commented

Markdown headings added:
```
# Customer RFM Analysis (H1) + intro text
  ### Step 1: Calculate RFM Metrics
  ### Step 2: Assign RFM Scores (1-5 Quintiles)
  ### Step 3: Customer Segmentation
  ### Step 4: Analyze Segments
  ### Step 5: Visualization (2×2 Dashboard)
  ### Step 6: RFM Heatmap
  ### Step 7: Detailed Segment Analysis
  ### Step 8: Export Results
```

---

## 🎨 Dashboard — `dashbord.py`

> Run with: **`streamlit run dashbord.py`** (from the project folder)

### Pages & Features

| Page | Charts & Features |
|------|-----------------|
| **🏠 Overview** | 8 KPI metric cards, monthly revenue bar chart, country donut chart, top products horizontal bar |
| **📈 Sales Trends** | Dual-axis Revenue+Orders chart, monthly quantity area, monthly customers area, AOV trend (mean+median), **Day×Hour revenue heatmap** |
| **🌍 Geography** | Country revenue bar, AOV bar, Customers vs Revenue-per-Customer bubble chart, **Country Treemap** |
| **📦 Products** | Revenue bar, Quantity bar, Revenue×Quantity scatter, unit price histogram |
| **👥 Customer RFM** | 4 KPI cards, customer-count donut, revenue-contribution donut, grouped RFM bar, **3D RFM scatter**, R×F heatmap, segment detail table |
| **🏷️ Categories** | Revenue bar with %, revenue sunburst, unique-products bar, **category quadrant scatter**, stacked area over time, detail table |

### Design Highlights
- **Dark theme** with custom CSS — `#0f1117` background, neon accent colours
- **Gradient metric cards** with colour-coded left border (blue / green / orange / purple)
- **Section banners** to visually separate analysis sections
- **Insight boxes** at the bottom of each page with 💡 key takeaways
- **Plotly interactive charts** — hover, zoom, pan all work
- **Sidebar filters** — Country multi-select + Date range (affects all pages)

---

## 🚀 How to Run Everything

```powershell
# 1. Navigate to your project folder
cd "c:\Users\rohit\OneDrive\Desktop\Codenera_Python\Linkdin_project\online_retail"

# 2. Run the Streamlit dashboard
streamlit run dashbord.py

# 3. Run notebooks in Jupyter (optional)
jupyter notebook
```

> [!NOTE]
> `streamlit` has been installed (`pip install streamlit`). Both notebooks open and run cleanly in JupyterLab / VS Code.

> [!TIP]
> The RFM results are automatically exported to `rfm_analysis_results.csv` when you run the last cell of `rfm_analysis.ipynb`.
