import sys
import json
import numpy as np
import pandas as pd
from pathlib import Path
import xgboost as xgb
from sklearn.metrics import r2_score, mean_absolute_error, mean_squared_error

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.features.rx_features import RxResponseFeatureGenerator

def main():
    print("=" * 70)
    print("PRIORITY 1: RX RESPONSE MODEL LOW R^2 DIAGNOSTIC")
    print("=" * 70)
    
    # 1. Ingest Data & Build Features
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    rx_gen = RxResponseFeatureGenerator(dfs["samples"], dfs["rx"], dfs["hcps"], dfs["medicines"])
    rx_df = rx_gen.generate_training_dataset()
    print(f"\n1. DATASET OVERVIEW:")
    print(f"Total Observed Allocation Records: {len(rx_df)}")
    
    # 2. Target Distribution Analysis
    target = rx_df["target_future_rx"]
    print("\n2. TARGET DISTRIBUTION (target_future_rx):")
    print(f"  Mean     : {target.mean():.4f}")
    print(f"  Std      : {target.std():.4f}")
    print(f"  Min      : {target.min():.4f}")
    print(f"  25%      : {target.quantile(0.25):.4f}")
    print(f"  Median   : {target.median():.4f}")
    print(f"  75%      : {target.quantile(0.75):.4f}")
    print(f"  Max      : {target.max():.4f}")
    print(f"  Zeroes   : {(target == 0).sum()} ({(target == 0).mean() * 100:.2f}%)")
    print(f"  Skewness : {target.skew():.4f}")
    
    # 3. Variance Decomposition (Group Fixed-Effects)
    print("\n3. VARIANCE EXPLAINED BY GROUP FACTORS (R^2 against Target):")
    for group_col in ["medicine_id", "hcp_id", "hospital_id", "location_id"]:
        if group_col in rx_df.columns:
            group_means = rx_df.groupby(group_col)["target_future_rx"].transform("mean")
            group_r2 = r2_score(target, group_means)
            n_unique = rx_df[group_col].nunique()
            print(f"  {group_col:15s} ({n_unique:5d} categories) R^2: {group_r2:.4f}")
            
    # 4. Feature Correlations & Baseline Regressor
    feature_cols = ["samples_given", "current_rx", "patient_volume", "experience_years"]
    print("\n4. FEATURE CORRELATIONS WITH TARGET:")
    for col in feature_cols:
        corr = rx_df[col].corr(target)
        print(f"  {col:20s}: Pearson r = {corr:.4f} (r^2 = {corr**2:.4f})")
        
    # Baseline Model Evaluation (80/20 Train/Test)
    n_train = int(len(rx_df) * 0.8)
    train_df = rx_df.iloc[:n_train]
    test_df = rx_df.iloc[n_train:]
    
    X_train, y_train = train_df[feature_cols], train_df["target_future_rx"]
    X_test, y_test = test_df[feature_cols], test_df["target_future_rx"]
    
    model_base = xgb.XGBRegressor(n_estimators=100, learning_rate=0.05, max_depth=4, random_state=42, monotone_constraints="(1, 0, 0, 0)")
    model_base.fit(X_train, y_train)
    y_pred_base = np.maximum(model_base.predict(X_test), 0)
    
    r2_base = r2_score(y_test, y_pred_base)
    mae_base = mean_absolute_error(y_test, y_pred_base)
    rmse_base = np.sqrt(mean_squared_error(y_test, y_pred_base))
    
    print("\n5. BASELINE MODEL PERFORMANCE (4 Features):")
    print(f"  Test R^2  : {r2_base:.4f}")
    print(f"  Test MAE  : {mae_base:.4f}")
    print(f"  Test RMSE : {rmse_base:.4f}")
    
    # Feature Importances
    importances = model_base.feature_importances_
    print("\n6. BASELINE FEATURE IMPORTANCE (Gain Weight):")
    for col, imp in zip(feature_cols, importances):
        print(f"  {col:20s}: {imp * 100:.2f}%")
        
    # 7. Experimental Enhancements
    print("\n7. EXPERIMENTAL ENHANCEMENTS:")
    
    # Experiment A: Log Target Transformation
    y_train_log = np.log1p(y_train)
    model_log = xgb.XGBRegressor(n_estimators=100, learning_rate=0.05, max_depth=4, random_state=42, monotone_constraints="(1, 0, 0, 0)")
    model_log.fit(X_train, y_train_log)
    y_pred_log = np.expm1(model_log.predict(X_test))
    y_pred_log = np.maximum(y_pred_log, 0)
    
    r2_log = r2_score(y_test, y_pred_log)
    mae_log = mean_absolute_error(y_test, y_pred_log)
    print(f"  Exp A (Log Target ln(1+y))     : Test R^2 = {r2_log:.4f}, MAE = {mae_log:.4f}")
    
    # Experiment B: Additional Features (Interaction terms)
    rx_df_ext = rx_df.copy()
    rx_df_ext["samples_x_patient_vol"] = rx_df_ext["samples_given"] * rx_df_ext["patient_volume"]
    rx_df_ext["current_rx_per_vol"] = rx_df_ext["current_rx"] / (rx_df_ext["patient_volume"] + 1)
    
    ext_cols = feature_cols + ["samples_x_patient_vol", "current_rx_per_vol"]
    
    X_train_ext = rx_df_ext.iloc[:n_train][ext_cols]
    X_test_ext = rx_df_ext.iloc[n_train:][ext_cols]
    
    model_ext = xgb.XGBRegressor(n_estimators=100, learning_rate=0.05, max_depth=4, random_state=42, monotone_constraints="(1, 0, 0, 0, 1, 0)")
    model_ext.fit(X_train_ext, y_train)
    y_pred_ext = np.maximum(model_ext.predict(X_test_ext), 0)
    r2_ext = r2_score(y_test, y_pred_ext)
    mae_ext = mean_absolute_error(y_test, y_pred_ext)
    print(f"  Exp B (With Interaction Features): Test R^2 = {r2_ext:.4f}, MAE = {mae_ext:.4f}")
    
    # 8. Synthetic Noise & Residual Variance Analysis
    print("\n8. SYNTHETIC GENERATION RELATIONSHIP & NOISE ESTIMATION:")
    var_total = np.var(y_test)
    var_resid = np.var(y_test - y_pred_base)
    print(f"  Total Target Variance          : {var_total:.4f}")
    print(f"  Residual (Unexplained) Variance: {var_resid:.4f}")
    print(f"  Proportion Unexplained Noise   : {var_resid / var_total * 100:.2f}%")
    
    print("=" * 70)

if __name__ == "__main__":
    main()
