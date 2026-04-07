"""
=============================================================================
 Advertising Budget Allocation & Performance Analysis
 Dataset Generation Module (Synthetic Supplement)
=============================================================================
 This script demonstrates how to generate a synthetic dataset that mirrors
 the structure of the real "Advertising Budget Allocation Dataset.csv"
 (246,570 rows x 20 columns). The real dataset is used in the pipeline;
 this script is provided to show Big Data generation capability.
=============================================================================
"""

import os
import random
import numpy as np
import pandas as pd

SEED = 42
random.seed(SEED)
np.random.seed(SEED)

NUM_ROWS = 250_000
OUTPUT_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "synthetic_ad_budget_dataset.csv")

# ---------------------------------------------------------------------------
# Reference distributions (modeled after real dataset)
# ---------------------------------------------------------------------------
GENDERS = ["Male", "Female", "Other"]
GENDER_WEIGHTS = [0.40, 0.40, 0.20]

REGIONS = ["North", "South", "East", "West", "Central"]
REGION_WEIGHTS = [0.22, 0.20, 0.20, 0.20, 0.18]

LOYALTY_STATUSES = ["New", "Returning", "Loyal", "VIP"]
LOYALTY_WEIGHTS = [0.30, 0.30, 0.25, 0.15]

SHOPPING_CATEGORIES = ["Electronics", "Fashion", "Grocery", "Beauty", "Home & Living"]
CATEGORY_WEIGHTS = [0.22, 0.22, 0.20, 0.18, 0.18]

PROMO_SENSITIVITY = ["Low", "Medium", "High"]
PROMO_WEIGHTS = [0.33, 0.34, 0.33]

PAYMENT_METHODS = ["UPI", "Card", "Wallet", "COD"]
PAYMENT_WEIGHTS = [0.30, 0.25, 0.25, 0.20]

SEASONALITY = ["Non-Festive", "Festive", "Sale"]
SEASON_WEIGHTS = [0.50, 0.25, 0.25]

BUDGET_ALLOC = ["Low", "Medium", "High"]
BUDGET_WEIGHTS = [0.33, 0.34, 0.33]

# Revenue multipliers by category (Electronics/Fashion earn more)
CATEGORY_REV_MULT = {
    "Electronics": 1.3, "Fashion": 1.1, "Grocery": 0.9,
    "Beauty": 1.0, "Home & Living": 1.05,
}

SEASON_REV_MULT = {"Non-Festive": 1.0, "Festive": 1.4, "Sale": 1.25}

LOYALTY_CLV_MULT = {"New": 0.6, "Returning": 1.0, "Loyal": 1.4, "VIP": 1.8}


def generate_dataset() -> pd.DataFrame:
    """Build a synthetic advertising budget allocation dataset."""
    print(f"Generating {NUM_ROWS:,} synthetic rows ...")

    gender = np.random.choice(GENDERS, NUM_ROWS, p=GENDER_WEIGHTS)
    region = np.random.choice(REGIONS, NUM_ROWS, p=REGION_WEIGHTS)
    loyalty = np.random.choice(LOYALTY_STATUSES, NUM_ROWS, p=LOYALTY_WEIGHTS)
    category = np.random.choice(SHOPPING_CATEGORIES, NUM_ROWS, p=CATEGORY_WEIGHTS)
    promo = np.random.choice(PROMO_SENSITIVITY, NUM_ROWS, p=PROMO_WEIGHTS)
    payment = np.random.choice(PAYMENT_METHODS, NUM_ROWS, p=PAYMENT_WEIGHTS)
    season = np.random.choice(SEASONALITY, NUM_ROWS, p=SEASON_WEIGHTS)
    budget_alloc = np.random.choice(BUDGET_ALLOC, NUM_ROWS, p=BUDGET_WEIGHTS)

    # CLV: base uniform $500-$50000, scaled by loyalty
    clv_base = np.random.uniform(500, 50000, NUM_ROWS)
    loyalty_mult = np.array([LOYALTY_CLV_MULT[l] for l in loyalty])
    clv = np.clip(clv_base * loyalty_mult, 500, 50000)

    # Purchase Frequency: 1-21
    purchase_freq = np.random.randint(1, 22, NUM_ROWS)

    # AOV: $100-$5000
    aov = np.random.uniform(100, 5000, NUM_ROWS)

    # Revenue: correlated with CLV, AOV, season, category
    cat_mult = np.array([CATEGORY_REV_MULT[c] for c in category])
    sea_mult = np.array([SEASON_REV_MULT[s] for s in season])
    revenue = np.clip(
        aov * purchase_freq * 0.4 * cat_mult * sea_mult * np.random.uniform(0.5, 1.5, NUM_ROWS),
        200, 90000,
    )

    # Conversion Rate: 1%-40%
    conversion_rate = np.random.uniform(0.01, 0.40, NUM_ROWS)

    # CAC: $50-$3000
    cac = np.random.uniform(50, 3000, NUM_ROWS)

    # ROAS: correlated with revenue/CAC (discrete: 0.5-8)
    roas_raw = revenue / (cac * purchase_freq)
    roas = np.clip(np.round(roas_raw * 2) / 2, 0.5, 8.0)

    # Engagement Score: 0-100
    engagement = np.random.uniform(0, 100, NUM_ROWS)

    # Churn Probability: 0.08-1.0
    churn = np.random.uniform(0.08, 1.0, NUM_ROWS)

    # Recency: 0-364 days
    recency = np.random.randint(0, 365, NUM_ROWS)

    # Website Visit Frequency: 1-99 monthly
    visit_freq = np.random.randint(1, 100, NUM_ROWS)

    # Discount Usage Rate: 0-0.93
    discount_rate = np.random.uniform(0, 0.93, NUM_ROWS)

    df = pd.DataFrame({
        "Gender": gender,
        "Region": region,
        "Loyalty Status": loyalty,
        "Shopping Category": category,
        "Promotion Sensitivity": promo,
        "Payment Method": payment,
        "Seasonality": season,
        "Customer Lifetime Value (CLV)": np.round(clv, 5),
        "Total Revenue Generated": np.round(revenue, 5),
        "Purchase Frequency": purchase_freq,
        "Average Order Value (AOV)": np.round(aov, 6),
        "Conversion Rate": np.round(conversion_rate, 6),
        "Customer Acquisition Cost (CAC)": np.round(cac, 6),
        "Return on Ad Spend (ROAS)": roas,
        "Engagement Score": np.round(engagement, 6),
        "Churn Probability": np.round(churn, 6),
        "Recency (Days Since Last Purchase)": recency,
        "Website/App Visit Frequency (Monthly)": visit_freq,
        "Discount Usage Rate": np.round(discount_rate, 6),
        "Advertising Budget Allocation": budget_alloc,
    })

    print(f"Dataset shape: {df.shape}")
    print(f"\nSample rows:\n{df.head(5).to_string(index=False)}")
    return df


if __name__ == "__main__":
    df = generate_dataset()
    df.to_csv(OUTPUT_FILE, index=False)
    print(f"\nSynthetic dataset saved -> {OUTPUT_FILE}")
    print(f"\nDescriptive Statistics:\n{df.describe().to_string()}")
