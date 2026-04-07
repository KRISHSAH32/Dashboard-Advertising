"""
=============================================================================
 Advertising Budget Allocation & Performance Analysis
 PySpark Data Pipeline
=============================================================================
 End-to-end Big Data pipeline on the Advertising Budget Allocation Dataset:
   1. Load CSV (246,570 rows) into Spark DataFrame
   2. Clean data (nulls, duplicates, type validation)
   3. Feature engineering (Cost per Conversion, Revenue/CLV ratio, etc.)
   4. Aggregations & analytical transformations
   5. Business-insight queries
   6. Export processed dataset for the Streamlit dashboard
=============================================================================
"""

import os
import sys
from pyspark.sql import SparkSession, Window
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType, StructField, StringType, FloatType,
    IntegerType, DoubleType,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))BD
RAW_CSV = os.path.join(BASE_DIR, "Advertising Budget Allocation Dataset.csv")
PROCESSED_CSV = os.path.join(BASE_DIR, "processed_advertising_data.csv")
ANALYTICS_DIR = os.path.join(BASE_DIR, "analytics_output")

# ---------------------------------------------------------------------------
# 1. Spark Session
# ---------------------------------------------------------------------------
spark = (
    SparkSession.builder
    .appName("AdvertisingBudgetAnalysis")
    .master("local[*]")
    .config("spark.driver.memory", "4g")
    .config("spark.sql.shuffle.partitions", "8")
    .getOrCreate()
)
spark.sparkContext.setLogLevel("WARN")
print("Spark session created.")

# ---------------------------------------------------------------------------
# 2. Schema & Data Loading
# ---------------------------------------------------------------------------
schema = StructType([
    StructField("Gender",                                StringType(),  True),
    StructField("Region",                                StringType(),  True),
    StructField("Loyalty_Status",                        StringType(),  True),
    StructField("Shopping_Category",                     StringType(),  True),
    StructField("Promotion_Sensitivity",                 StringType(),  True),
    StructField("Payment_Method",                        StringType(),  True),
    StructField("Seasonality",                           StringType(),  True),
    StructField("CLV",                                   DoubleType(),  True),
    StructField("Total_Revenue",                         DoubleType(),  True),
    StructField("Purchase_Frequency",                    IntegerType(), True),
    StructField("AOV",                                   DoubleType(),  True),
    StructField("Conversion_Rate",                       DoubleType(),  True),
    StructField("CAC",                                   DoubleType(),  True),
    StructField("ROAS",                                  DoubleType(),  True),
    StructField("Engagement_Score",                      DoubleType(),  True),
    StructField("Churn_Probability",                     DoubleType(),  True),
    StructField("Recency_Days",                          IntegerType(), True),
    StructField("Visit_Frequency_Monthly",               IntegerType(), True),
    StructField("Discount_Usage_Rate",                   DoubleType(),  True),
    StructField("Ad_Budget_Allocation",                  StringType(),  True),
])

if not os.path.exists(RAW_CSV):
    print(f"ERROR: CSV not found at {RAW_CSV}")
    sys.exit(1)

raw_df = (
    spark.read
    .option("header", "true")
    .schema(schema)
    .csv(RAW_CSV)
)

row_count = raw_df.count()
print(f"Loaded {row_count:,} rows from CSV.")
raw_df.printSchema()

# ---------------------------------------------------------------------------
# 3. Data Cleaning
# ---------------------------------------------------------------------------
print("\n=== DATA CLEANING ===")

# 3a. Remove exact-duplicate rows
before_dedup = raw_df.count()
clean_df = raw_df.dropDuplicates()
after_dedup = clean_df.count()
print(f"Duplicates removed: {before_dedup - after_dedup:,}")

# 3b. Handle missing values
numeric_cols = [
    "CLV", "Total_Revenue", "AOV", "Conversion_Rate",
    "CAC", "ROAS", "Engagement_Score", "Churn_Probability",
    "Discount_Usage_Rate",
]
int_cols = ["Purchase_Frequency", "Recency_Days", "Visit_Frequency_Monthly"]
categorical_cols = [
    "Gender", "Region", "Loyalty_Status", "Shopping_Category",
    "Promotion_Sensitivity", "Payment_Method", "Seasonality",
    "Ad_Budget_Allocation",
]

for col_name in numeric_cols:
    median_val = (
        clean_df.select(
            F.percentile_approx(F.col(col_name).cast("double"), 0.5).alias("med")
        ).first()["med"]
    )
    if median_val is None:
        median_val = 0.0
    clean_df = clean_df.fillna({col_name: float(median_val)})
    print(f"  Filled nulls in {col_name} with median = {median_val:,.4f}")

for col_name in int_cols:
    median_val = (
        clean_df.select(
            F.percentile_approx(F.col(col_name).cast("double"), 0.5).alias("med")
        ).first()["med"]
    )
    if median_val is None:
        median_val = 0
    clean_df = clean_df.fillna({col_name: int(median_val)})

for col_name in categorical_cols:
    clean_df = clean_df.fillna({col_name: "Unknown"})

# 3c. Clamp impossible values
clean_df = clean_df.withColumn("Conversion_Rate", F.when(F.col("Conversion_Rate") < 0, 0.0).otherwise(F.col("Conversion_Rate")))
clean_df = clean_df.withColumn("Conversion_Rate", F.when(F.col("Conversion_Rate") > 1, 1.0).otherwise(F.col("Conversion_Rate")))
clean_df = clean_df.withColumn("Churn_Probability", F.when(F.col("Churn_Probability") < 0, 0.0).otherwise(F.col("Churn_Probability")))
clean_df = clean_df.withColumn("Churn_Probability", F.when(F.col("Churn_Probability") > 1, 1.0).otherwise(F.col("Churn_Probability")))

print(f"Cleaned dataset rows: {clean_df.count():,}")

# ---------------------------------------------------------------------------
# 4. Feature Engineering
# ---------------------------------------------------------------------------
print("\n=== FEATURE ENGINEERING ===")

featured_df = (
    clean_df
    # Cost per Conversion: CAC / Conversion_Rate (how much to acquire a converting customer)
    .withColumn(
        "Cost_Per_Conversion",
        F.when(F.col("Conversion_Rate") > 0, F.col("CAC") / F.col("Conversion_Rate"))
         .otherwise(0.0)
    )
    # Revenue to CLV Ratio: how much of the CLV is realized as revenue
    .withColumn(
        "Revenue_CLV_Ratio",
        F.when(F.col("CLV") > 0, F.col("Total_Revenue") / F.col("CLV"))
         .otherwise(0.0)
    )
    # Net Profit Proxy: Revenue - CAC * Purchase_Frequency
    .withColumn(
        "Net_Profit_Proxy",
        F.col("Total_Revenue") - (F.col("CAC") * F.col("Purchase_Frequency"))
    )
    # Customer Value Score: CLV * Conversion_Rate * (1 - Churn_Probability)
    .withColumn(
        "Customer_Value_Score",
        F.col("CLV") * F.col("Conversion_Rate") * (1 - F.col("Churn_Probability"))
    )
    # Engagement Tier
    .withColumn(
        "Engagement_Tier",
        F.when(F.col("Engagement_Score") >= 70, "High")
         .when(F.col("Engagement_Score") >= 40, "Medium")
         .otherwise("Low")
    )
    # Churn Risk Tier
    .withColumn(
        "Churn_Risk",
        F.when(F.col("Churn_Probability") >= 0.7, "High")
         .when(F.col("Churn_Probability") >= 0.4, "Medium")
         .otherwise("Low")
    )
    # Recency Tier
    .withColumn(
        "Recency_Tier",
        F.when(F.col("Recency_Days") <= 30, "Active")
         .when(F.col("Recency_Days") <= 90, "Warm")
         .when(F.col("Recency_Days") <= 180, "Cooling")
         .otherwise("Dormant")
    )
)

# Round derived numeric columns
for c in ["Cost_Per_Conversion", "Revenue_CLV_Ratio", "Net_Profit_Proxy", "Customer_Value_Score"]:
    featured_df = featured_df.withColumn(c, F.round(c, 4))

print("Added: Cost_Per_Conversion, Revenue_CLV_Ratio, Net_Profit_Proxy,")
print("       Customer_Value_Score, Engagement_Tier, Churn_Risk, Recency_Tier")

featured_df.select(
    "Region", "Shopping_Category", "CLV", "Total_Revenue", "ROAS",
    "Conversion_Rate", "CAC", "Revenue_CLV_Ratio", "Net_Profit_Proxy"
).show(10, truncate=False)

# ---------------------------------------------------------------------------
# 5. Analytical Transformations
# ---------------------------------------------------------------------------
print("\n=== ANALYTICAL TRANSFORMATIONS ===")

# 5a. Performance by Region
region_perf = (
    featured_df.groupBy("Region")
    .agg(
        F.count("*").alias("Customer_Count"),
        F.sum("Total_Revenue").alias("Total_Revenue"),
        F.avg("ROAS").alias("Avg_ROAS"),
        F.avg("CLV").alias("Avg_CLV"),
        F.avg("Conversion_Rate").alias("Avg_Conversion_Rate"),
        F.avg("CAC").alias("Avg_CAC"),
        F.avg("Churn_Probability").alias("Avg_Churn"),
        F.sum("Net_Profit_Proxy").alias("Total_Net_Profit"),
    )
    .orderBy(F.desc("Total_Revenue"))
)
print("--- Region Performance ---")
region_perf.show(truncate=False)

# 5b. Performance by Shopping Category
category_perf = (
    featured_df.groupBy("Shopping_Category")
    .agg(
        F.count("*").alias("Customer_Count"),
        F.sum("Total_Revenue").alias("Total_Revenue"),
        F.avg("ROAS").alias("Avg_ROAS"),
        F.avg("AOV").alias("Avg_AOV"),
        F.avg("Conversion_Rate").alias("Avg_Conversion_Rate"),
        F.avg("CAC").alias("Avg_CAC"),
        F.avg("Engagement_Score").alias("Avg_Engagement"),
    )
    .orderBy(F.desc("Avg_ROAS"))
)
print("--- Shopping Category Performance ---")
category_perf.show(truncate=False)

# 5c. Performance by Budget Allocation Level
budget_perf = (
    featured_df.groupBy("Ad_Budget_Allocation")
    .agg(
        F.count("*").alias("Customer_Count"),
        F.sum("Total_Revenue").alias("Total_Revenue"),
        F.avg("ROAS").alias("Avg_ROAS"),
        F.avg("Conversion_Rate").alias("Avg_Conversion_Rate"),
        F.avg("CAC").alias("Avg_CAC"),
        F.avg("CLV").alias("Avg_CLV"),
        F.sum("Net_Profit_Proxy").alias("Total_Net_Profit"),
    )
    .orderBy(F.desc("Avg_ROAS"))
)
print("--- Budget Allocation Performance ---")
budget_perf.show(truncate=False)

# 5d. Performance by Seasonality
season_perf = (
    featured_df.groupBy("Seasonality")
    .agg(
        F.count("*").alias("Customer_Count"),
        F.sum("Total_Revenue").alias("Total_Revenue"),
        F.avg("ROAS").alias("Avg_ROAS"),
        F.avg("Conversion_Rate").alias("Avg_Conv_Rate"),
        F.avg("Engagement_Score").alias("Avg_Engagement"),
    )
    .orderBy(F.desc("Avg_ROAS"))
)
print("--- Seasonality Performance ---")
season_perf.show(truncate=False)

# 5e. Loyalty Status Analysis
loyalty_perf = (
    featured_df.groupBy("Loyalty_Status")
    .agg(
        F.count("*").alias("Customer_Count"),
        F.avg("CLV").alias("Avg_CLV"),
        F.avg("Total_Revenue").alias("Avg_Revenue"),
        F.avg("ROAS").alias("Avg_ROAS"),
        F.avg("Churn_Probability").alias("Avg_Churn"),
        F.avg("Purchase_Frequency").alias("Avg_Purchase_Freq"),
    )
    .orderBy(F.desc("Avg_CLV"))
)
print("--- Loyalty Status Analysis ---")
loyalty_perf.show(truncate=False)

# ---------------------------------------------------------------------------
# 6. Business Insight Queries
# ---------------------------------------------------------------------------
print("\n=== BUSINESS INSIGHTS ===")

# 6a. Best region by ROAS
best_region = region_perf.orderBy(F.desc("Avg_ROAS")).first()
print(f"Best region by Avg ROAS: {best_region['Region']} (ROAS = {best_region['Avg_ROAS']:.4f})")

# 6b. Best shopping category by ROAS
best_cat = category_perf.first()
print(f"Best category by Avg ROAS: {best_cat['Shopping_Category']} (ROAS = {best_cat['Avg_ROAS']:.4f})")

# 6c. Which budget allocation tier is most efficient?
best_budget = budget_perf.first()
print(f"Most efficient budget tier: {best_budget['Ad_Budget_Allocation']} (ROAS = {best_budget['Avg_ROAS']:.4f})")

# 6d. High-value customers at risk (VIP/Loyal + high churn)
at_risk = (
    featured_df
    .filter(
        (F.col("Loyalty_Status").isin("VIP", "Loyal")) &
        (F.col("Churn_Probability") >= 0.7)
    )
    .groupBy("Region", "Shopping_Category")
    .agg(
        F.count("*").alias("At_Risk_Count"),
        F.avg("CLV").alias("Avg_CLV"),
        F.sum("Total_Revenue").alias("Revenue_At_Risk"),
    )
    .orderBy(F.desc("Revenue_At_Risk"))
)
print("\n--- High-Value Customers at Churn Risk (VIP/Loyal, Churn >= 0.7) ---")
at_risk.show(20, truncate=False)

# 6e. Best category per region
w = Window.partitionBy("Region").orderBy(F.desc("Avg_ROAS"))
best_cat_per_region = (
    featured_df.groupBy("Region", "Shopping_Category")
    .agg(F.avg("ROAS").alias("Avg_ROAS"), F.sum("Total_Revenue").alias("Revenue"))
    .withColumn("rank", F.row_number().over(w))
    .filter(F.col("rank") == 1)
    .drop("rank")
    .orderBy("Region")
)
print("\n--- Best Shopping Category per Region ---")
best_cat_per_region.show(truncate=False)

# 6f. Payment method efficiency
payment_perf = (
    featured_df.groupBy("Payment_Method")
    .agg(
        F.count("*").alias("Count"),
        F.avg("ROAS").alias("Avg_ROAS"),
        F.avg("AOV").alias("Avg_AOV"),
        F.avg("Conversion_Rate").alias("Avg_Conv_Rate"),
    )
    .orderBy(F.desc("Avg_ROAS"))
)
print("\n--- Payment Method Performance ---")
payment_perf.show(truncate=False)

# ---------------------------------------------------------------------------
# 7. Save Processed Data
# ---------------------------------------------------------------------------
print("\n=== SAVING PROCESSED DATA ===")

processed_pdf = featured_df.toPandas()
processed_pdf.to_csv(PROCESSED_CSV, index=False)
print(f"Processed CSV saved -> {PROCESSED_CSV}  ({len(processed_pdf):,} rows)")

os.makedirs(ANALYTICS_DIR, exist_ok=True)
region_perf.toPandas().to_csv(os.path.join(ANALYTICS_DIR, "region_performance.csv"), index=False)
category_perf.toPandas().to_csv(os.path.join(ANALYTICS_DIR, "category_performance.csv"), index=False)
budget_perf.toPandas().to_csv(os.path.join(ANALYTICS_DIR, "budget_allocation_performance.csv"), index=False)
season_perf.toPandas().to_csv(os.path.join(ANALYTICS_DIR, "seasonality_performance.csv"), index=False)
loyalty_perf.toPandas().to_csv(os.path.join(ANALYTICS_DIR, "loyalty_performance.csv"), index=False)
best_cat_per_region.toPandas().to_csv(os.path.join(ANALYTICS_DIR, "best_category_per_region.csv"), index=False)
print(f"Analytics CSVs saved -> {ANALYTICS_DIR}/")

spark.stop()
print("\nPipeline complete.")
