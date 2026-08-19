import sys
import json
import numpy as np
import pandas as pd
from pathlib import Path
import xgboost as xgb
from sklearn.metrics import mean_absolute_error, mean_squared_error

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.sales_features import SalesFeatureGenerator

def main():
    print("=" * 70)
    print("PRIORITY 3: DEMAND FORECASTING ERROR DIAGNOSTIC")
    print("=" * 70)
    
    # 1. Ingest Data & Generate Features
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    gen = SalesFeatureGenerator(dfs["sales"])
    demand_df = gen.generate_features()
    
    # Target distribution
    target = demand_df["target_units_sold"]
    print("\n1. HISTORICAL SALES TARGET DISTRIBUTION (target_units_sold):")
    print(f"  Mean     : {target.mean():.4f}")
    print(f"  Std      : {target.std():.4f}")
    print(f"  Min      : {target.min():.4f}")
    print(f"  25%      : {target.quantile(0.25):.4f}")
    print(f"  Median   : {target.median():.4f}")
    print(f"  75%      : {target.quantile(0.75):.4f}")
    print(f"  Max      : {target.max():.4f}")
    print(f"  Zeroes (0 units): {(target == 0).sum()} ({(target == 0).mean() * 100:.2f}%)")
    print(f"  Low count (1-5 units): {(target.between(1, 5)).sum()} ({(target.between(1, 5)).mean() * 100:.2f}%)")
    
    # Train/Val/Test Split (Chronological by period)
    periods = sorted(demand_df["period"].unique())
    train_periods = periods[:14]
    test_periods = periods[17:]
    
    train_df = demand_df[demand_df["period"].isin(train_periods)]
    test_df = demand_df[demand_df["period"].isin(test_periods)]
    
    feature_cols = [c for c in demand_df.columns if c not in ["medicine_id", "location_id", "period", "units_sold", "target_units_sold"]]
    
    X_train, y_train = train_df[feature_cols], train_df["target_units_sold"]
    X_test, y_test = test_df[feature_cols], test_df["target_units_sold"]
    
    # Base XGBoost
    model = xgb.XGBRegressor(n_estimators=100, learning_rate=0.05, max_depth=5, random_state=42)
    model.fit(X_train, y_train)
    y_pred = np.maximum(model.predict(X_test), 0)
    
    # 2. Error Breakdown by Demand Tier
    print("\n2. ERROR BREAKDOWN BY DEMAND TIER (Demonstrating Denominator Bias):")
    test_analysis = test_df.copy()
    test_analysis["y_true"] = y_test.values
    test_analysis["y_pred"] = y_pred
    test_analysis["abs_err"] = np.abs(test_analysis["y_pred"] - test_analysis["y_true"])
    test_analysis["ape"] = np.where(test_analysis["y_true"] > 0, test_analysis["abs_err"] / test_analysis["y_true"], 0)
    
    tiers = [
        ("Zero Demand (0 units)", test_analysis[test_analysis["y_true"] == 0]),
        ("Low Demand (1-3 units)", test_analysis[test_analysis["y_true"].between(1, 3)]),
        ("Med Demand (4-10 units)", test_analysis[test_analysis["y_true"].between(4, 10)]),
        ("High Demand (>10 units)", test_analysis[test_analysis["y_true"] > 10])
    ]
    
    for name, sub in tiers:
        if len(sub) > 0:
            mae_tier = sub["abs_err"].mean()
            mape_tier = sub["ape"].mean() * 100
            wape_tier = (sub["abs_err"].sum() / sub["y_true"].sum() * 100) if sub["y_true"].sum() > 0 else 0.0
            print(f"  {name:25s} (n={len(sub):5d}): MAE = {mae_tier:.2f}, MAPE = {mape_tier:.2f}%, WAPE = {wape_tier:.2f}%")
            
    # 3. WAPE at Aggregated Levels
    print("\n3. AGGREGATED DEMAND WAPE (Location & Period Levels):")
    
    # Location level
    loc_agg = test_analysis.groupby(["location_id", "period"])[["y_true", "y_pred"]].sum()
    loc_wape = (loc_agg["y_pred"] - loc_agg["y_true"]).abs().sum() / loc_agg["y_true"].sum() * 100
    print(f"  Location-Level Monthly WAPE: {loc_wape:.2f}%")
    
    # Total National Level
    nat_agg = test_analysis.groupby("period")[["y_true", "y_pred"]].sum()
    nat_wape = (nat_agg["y_pred"] - nat_agg["y_true"]).abs().sum() / nat_agg["y_true"].sum() * 100
    print(f"  Total National Monthly WAPE: {nat_wape:.2f}%")
    
    print("=" * 70)

if __name__ == "__main__":
    main()
