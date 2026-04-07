# Advertising Budget Allocation & Performance Analysis

## Big Data & Cloud Computing Capstone Project

A complete end-to-end Big Data pipeline that processes 246,570 advertising records with **PySpark** and visualizes insights through an interactive **Streamlit** dashboard -- demonstrating how companies can optimize advertising budget allocation, reduce churn, and maximize ROAS.

---

## 1. Problem Statement

Companies allocate advertising budgets across tiers (Low, Medium, High) to acquire and retain customers across regions and product categories. Key business questions:

- **Which budget allocation tier delivers the best ROAS?**
- **Which shopping categories and regions generate the highest revenue?**
- **How do loyalty status, seasonality, and promotions impact performance?**
- **Which high-value customers are at risk of churning?**
- **What is the optimal budget allocation strategy per region/category?**

This project builds a scalable Big Data pipeline to clean, enrich, and analyze the dataset, then surfaces actionable insights through an interactive dashboard.

---

## 2. Dataset Description

**Source**: `Advertising Budget Allocation Dataset.csv` (246,570 rows x 20 columns)

| Column | Type | Description |
|---|---|---|
| Gender | String | Male, Female, Other |
| Region | String | North, South, East, West, Central |
| Loyalty Status | String | New, Returning, Loyal, VIP |
| Shopping Category | String | Electronics, Fashion, Grocery, Beauty, Home & Living |
| Promotion Sensitivity | String | Low, Medium, High |
| Payment Method | String | UPI, Card, Wallet, COD |
| Seasonality | String | Non-Festive, Festive, Sale |
| Customer Lifetime Value (CLV) | Float | $500 -- $50,000 |
| Total Revenue Generated | Float | $200 -- $85,832 |
| Purchase Frequency | Integer | 1 -- 21 purchases |
| Average Order Value (AOV) | Float | $100 -- $5,000 |
| Conversion Rate | Float | 1% -- 40% |
| Customer Acquisition Cost (CAC) | Float | $50 -- $3,000 |
| Return on Ad Spend (ROAS) | Float | 0.5 -- 8.0 |
| Engagement Score | Float | 0 -- 98 |
| Churn Probability | Float | 8% -- 100% |
| Recency (Days Since Last Purchase) | Integer | 0 -- 364 days |
| Website/App Visit Frequency | Integer | 1 -- 99 monthly visits |
| Discount Usage Rate | Float | 0% -- 93% |
| Advertising Budget Allocation | String | Low, Medium, High |

### Derived Metrics (added by PySpark pipeline)

| Metric | Formula | Purpose |
|---|---|---|
| Cost_Per_Conversion | CAC / Conversion_Rate | True cost to acquire a converting customer |
| Revenue_CLV_Ratio | Revenue / CLV | How much lifetime value is realized |
| Net_Profit_Proxy | Revenue - (CAC x Purchase_Freq) | Profitability estimate |
| Customer_Value_Score | CLV x Conv_Rate x (1 - Churn) | Composite customer quality score |
| Engagement_Tier | High / Medium / Low | Based on Engagement Score thresholds |
| Churn_Risk | High / Medium / Low | Based on Churn Probability thresholds |
| Recency_Tier | Active / Warm / Cooling / Dormant | Based on days since last purchase |

---

## 3. Architecture

```
+----------------------------------------------------------------------+
|                        ARCHITECTURE DIAGRAM                          |
+----------------------------------------------------------------------+
|                                                                      |
|  +--------------+    +-----------+    +-------------------+          |
|  | Real Dataset |    |  Storage  |    |  PySpark Engine   |          |
|  | (246K rows)  |--->|  (CSV)    |--->|  (local[*])       |          |
|  +--------------+    +-----------+    +--------+----------+          |
|                                               |                      |
|  +--------------+                             v                      |
|  | Synthetic    |                    +----------------+              |
|  | Generator    |                    | Data Cleaning  |              |
|  | (Optional)   |                    | - Nulls        |              |
|  +--------------+                    | - Duplicates   |              |
|                                      | - Value clamps |              |
|                                      +-------+--------+              |
|                                              |                       |
|                                              v                       |
|                                      +----------------+              |
|                                      | Feature        |              |
|                                      | Engineering    |              |
|                                      | - CPC, NPP     |              |
|                                      | - Tiers, Score |              |
|                                      +-------+--------+              |
|                                              |                       |
|                                              v                       |
|                                      +----------------+              |
|                                      | Aggregations   |              |
|                                      | & Analytics    |              |
|                                      +-------+--------+              |
|                                              |                       |
|                           +------------------+------------------+    |
|                           v                  v                  v    |
|                    +-----------+      +-----------+     +---------+  |
|                    | Processed |      | Analytics |     |Streamlit|  |
|                    | CSV       |      | CSVs      |     |Dashboard|  |
|                    +-----------+      +-----------+     +---------+  |
+----------------------------------------------------------------------+
```

### Workflow Steps

| Step | Component | Action |
|------|-----------|--------|
| 1 | `Advertising Budget Allocation Dataset.csv` | Real dataset (246,570 rows) |
| 2 | `generate_dataset.py` | (Optional) Generates 250K synthetic rows with same schema |
| 3 | `pyspark_pipeline.py` | Loads CSV into Spark DataFrame with explicit schema |
| 4 | Cleaning stage | Removes duplicates, fills nulls with medians, clamps values |
| 5 | Feature engineering | Computes CPC, Revenue/CLV ratio, Net Profit, Value Score, Tiers |
| 6 | Analytics stage | Aggregations by region, category, budget tier, seasonality, loyalty |
| 7 | Insight queries | Best region, best category, high-value churn risk, payment analysis |
| 8 | Export | Saves processed CSV + 6 analytics CSVs |
| 9 | `dashboard.py` | Streamlit reads processed CSV, renders interactive charts |

---

## 4. Tools & Technologies

| Tool | Purpose | Why Chosen |
|------|---------|------------|
| **PySpark** | Distributed data processing | Handles 246K rows; scales to billions on a cluster |
| **Pandas** | CSV export bridge | Convenient Spark-to-CSV conversion |
| **NumPy** | Numerical operations | Efficient array math in data generation |
| **Streamlit** | Interactive dashboard | Rapid prototyping, built-in widgets, zero JS needed |
| **Plotly** | Rich visualizations | Hover tooltips, zoom, pan, professional appearance |

---

## 5. How to Run

### Prerequisites
- Python 3.9+
- Java 8 or 11 (required by PySpark)

### Installation
```bash
pip install -r requirements.txt
```

### Execution (run in order)
```bash
# Step 1 -- Run PySpark pipeline on the real dataset
python pyspark_pipeline.py

# Step 2 -- Launch the interactive dashboard
streamlit run dashboard.py --server.headless true

# (Optional) Generate synthetic dataset
python generate_dataset.py
```

---

## 6. Dashboard Overview

### KPI Cards (top row)
- **Total Revenue** -- sum of all revenue in filtered view
- **Avg ROAS** -- mean return on ad spend
- **Avg CLV** -- mean customer lifetime value
- **Avg Conversion Rate** -- conversion percentage
- **Avg CAC** -- mean customer acquisition cost
- **Customer Count** -- records matching current filters

### Visualizations

| Chart | Type | Insight |
|-------|------|---------|
| ROAS by Region | Bar | Compare regional ad efficiency |
| ROAS by Shopping Category | Bar | Which product verticals perform best |
| Revenue by Budget Allocation | Donut Pie | Budget tier revenue distribution |
| CLV vs Revenue | Scatter | Customer value correlation |
| Region x Category Heatmap | Heatmap | Best category in each region |
| CLV & ROAS by Loyalty Status | Combo | How loyalty drives value and returns |
| Revenue by Seasonality | Bar | Festive vs Sale vs Non-Festive impact |
| Conversion Rate Distribution | Histogram | Distribution across budget tiers |
| Payment Method Performance | Bar | Which payment methods correlate with ROAS |
| Churn vs Engagement | Scatter | Identify at-risk engaged customers |
| Revenue by Gender | Bar | Gender-based revenue comparison |
| ROAS by Promotion Sensitivity | Bar | Promotion impact on returns |
| Revenue by Recency Tier | Bar | Active vs Dormant customer value |
| Best Category per Region | Table | Recommended focus per region |

### Sidebar Filters
- Region, Shopping Category, Budget Allocation, Loyalty Status, Seasonality, Gender

---

## 7. Business Insights & Recommendations

### 7.1 Budget Optimization Strategies

1. **Reallocate to high-ROAS tiers**: If "High" budget allocation delivers the same ROAS as "Medium", shift budget to "Medium" to improve cost efficiency.
2. **Regional focus**: Double down on regions showing highest ROAS; reduce spend in underperforming regions.
3. **Category-specific budgets**: Allocate more to Electronics/Fashion if they show higher ROAS than Grocery/Home & Living.

### 7.2 Customer Retention Priorities

1. **VIP/Loyal churn prevention**: The pipeline identifies high-CLV customers with churn probability >= 70%. Targeted retention campaigns for these segments can prevent significant revenue loss.
2. **Recency-based re-engagement**: "Dormant" customers (180+ days) need win-back campaigns; "Cooling" customers (90-180 days) need engagement nudges.

### 7.3 Seasonal & Promotional Strategy

| Period | Strategy |
|--------|----------|
| Festive | Increase budget -- higher revenue, leverage engagement spikes |
| Sale | Moderate budget -- good volume but watch margins (discount usage) |
| Non-Festive | Optimize -- focus on high-value segments, reduce broad spend |

### 7.4 Actionable Examples

- **Example 1**: If North region shows ROAS of 6.5x while Central shows 5.8x, reallocate 15% of Central's budget to North for estimated 8-10% revenue lift.
- **Example 2**: If VIP customers in "Electronics" have 30% churn risk, launch a loyalty rewards program targeting this segment to retain $X million in CLV.
- **Example 3**: If UPI users show higher conversion rates, offer UPI-exclusive promotions to boost conversions.

---

## 8. Scalability -- Why PySpark?

| Factor | Pandas | PySpark |
|--------|--------|---------|
| Data size limit | ~1-5 GB (RAM) | Petabytes (distributed) |
| Parallelism | Single-threaded | Multi-node, multi-core |
| Fault tolerance | None | Built-in (RDD lineage) |
| Lazy evaluation | No (eager) | Yes (optimized query plans) |

### How This Project Scales

1. **Local mode** (`local[*]`): Runs on all available CPU cores. Processes 246K rows in seconds.
2. **Cluster mode**: Same code runs on AWS EMR, Databricks, GCP Dataproc with zero changes.
3. **Data volume**: Replace CSV with S3/HDFS and process billions of customer records.
4. **Streaming**: PySpark Structured Streaming can process real-time customer events.

---

## 9. Project Structure

```
RItesh/
|-- Advertising Budget Allocation Dataset.csv  # Real dataset (246K rows)
|-- generate_dataset.py           # Synthetic data generation (optional)
|-- pyspark_pipeline.py           # PySpark data processing pipeline
|-- dashboard.py                  # Streamlit interactive dashboard
|-- requirements.txt              # Python dependencies
|-- README.md                     # This file
|-- processed_advertising_data.csv# [Generated] Cleaned & enriched dataset
|-- synthetic_ad_budget_dataset.csv # [Generated] Synthetic dataset
+-- analytics_output/             # [Generated] Aggregated analytics CSVs
    |-- region_performance.csv
    |-- category_performance.csv
    |-- budget_allocation_performance.csv
    |-- seasonality_performance.csv
    |-- loyalty_performance.csv
    +-- best_category_per_region.csv
```

---
