import os
import sys
import json
import platform
import datetime
import pandas as pd
import numpy as np
from pathlib import Path
from typing import Dict, Any
from src.utils.logger import logger

def run_preflight_discovery(project_root: str = "c:/ALONE") -> Dict[str, Any]:
    logger.info("Executing Phase 0 Pre-Flight Discovery & Dependency Mapping...")
    root = Path(project_root)
    
    logs_dir = root / "validation" / "audit_logs"
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Environment & Package Audit
    packages = ["pandas", "numpy", "xgboost", "ortools", "sentence_transformers", "sklearn", "fastapi", "sqlalchemy", "pydantic"]
    pkg_versions = {}
    for p in packages:
        try:
            mod = __import__(p)
            pkg_versions[p] = getattr(mod, "__version__", "installed")
        except ImportError:
            pkg_versions[p] = "NOT INSTALLED"
            
    preflight = {
        "project_root": str(root),
        "timestamp": datetime.datetime.now().isoformat(),
        "python_version": sys.version,
        "platform": platform.platform(),
        "packages": pkg_versions,
        "raw_datasets": {},
        "model_artifacts": {},
        "db_files": {},
        "modules": {}
    }
    
    # Raw datasets discovery
    raw_dir = root / "data" / "raw"
    if raw_dir.exists():
        for csv_file in raw_dir.glob("*.csv"):
            preflight["raw_datasets"][csv_file.name] = {
                "path": str(csv_file),
                "size_bytes": csv_file.stat().st_size,
                "exists": True
            }
            
    # DB files discovery
    db_file = root / "data" / "interim" / "antigravity_pharmaceutical.db"
    preflight["db_files"]["sqlite_db"] = {
        "path": str(db_file),
        "exists": db_file.exists(),
        "size_bytes": db_file.stat().st_size if db_file.exists() else 0
    }
    
    # Model artifacts discovery
    models_dir = root / "models"
    model_files = {
        "similarity_cache": models_dir / "medicine_similarity" / "similarity_cache.pkl",
        "demand_model": models_dir / "demand_forecast" / "demand_xgb_v1.pkl",
        "demand_metadata": models_dir / "demand_forecast" / "demand_xgb_v1_metadata.json",
        "rx_response_model": models_dir / "rx_response" / "rx_response_xgb_v1.pkl",
        "rx_response_metadata": models_dir / "rx_response" / "rx_response_xgb_v1_metadata.json"
    }
    
    for name, path in model_files.items():
        preflight["model_artifacts"][name] = {
            "path": str(path),
            "exists": path.exists(),
            "loadable": path.exists()
        }
        
    # Module discovery
    module_paths = {
        "ingestion": "src.data.ingestion",
        "preprocessing": "src.data.preprocessing",
        "validation": "src.data.validation",
        "similarity_engine": "src.models.similarity_engine",
        "demand_forecaster": "src.models.demand_forecaster",
        "rx_response_model": "src.models.rx_response_model",
        "hcp_features": "src.features.hcp_features",
        "sales_features": "src.features.sales_features",
        "rx_features": "src.features.rx_features",
        "roi_engine": "src.optimization.roi_engine",
        "candidate_generator": "src.optimization.candidate_generator",
        "allocation_optimizer": "src.optimization.allocation_optimizer",
        "what_if_engine": "src.scenarios.what_if_engine",
        "outcome_processor": "src.feedback.outcome_processor",
        "api_main": "src.api.main"
    }
    
    for name, mod_str in module_paths.items():
        try:
            __import__(mod_str)
            preflight["modules"][name] = {"module": mod_str, "status": "LOADABLE", "usable_for_validation": True}
        except Exception as e:
            preflight["modules"][name] = {"module": mod_str, "status": f"FAILED: {str(e)}", "usable_for_validation": False}
            
    # Save preflight inventory
    with open(logs_dir / "preflight_inventory.json", "w", encoding="utf-8") as f:
        json.dump(preflight, f, indent=2)
        
    # Save run manifest
    manifest = {
        "timestamp": datetime.datetime.now().isoformat(),
        "project_path": str(root),
        "python_version": sys.version,
        "package_versions": pkg_versions,
        "random_seed": 42,
        "dataset_version": "v1_synthetic_zip",
        "config_version": "default_config.yaml"
    }
    with open(logs_dir / "run_manifest.json", "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)
        
    # Save validation dependency map
    dep_map = {
        "validation_1_demand": {"exercised_module": "src.models.demand_forecaster", "dataset": "06_historical_sales.csv", "target": "units_sold"},
        "validation_2_rx_response": {"exercised_module": "src.models.rx_response_model", "dataset": "07_sample_distribution_history.csv + 05_historical_rx.csv", "target": "future_rx"},
        "validation_3_response_curves": {"exercised_module": "src.models.rx_response_model", "candidate_grid": [0, 10, 25, 50, 100, 150, 200]},
        "validation_4_incremental_rx": {"exercised_module": "src.models.rx_response_model", "formula": "predicted_rx(q) - baseline_rx"},
        "validation_5_hcp_potential": {"exercised_module": "src.features.hcp_features", "grain": "HCP x Medicine"},
        "validation_6_similarity": {"exercised_module": "src.models.similarity_engine", "model": "all-MiniLM-L6-v2", "metric": "cosine_similarity"},
        "validation_7_cold_start": {"exercised_module": "src.features.comparable_performance", "strategy": "similarity-weighted initial demand"},
        "validation_8_optimization": {"exercised_module": "src.optimization.allocation_optimizer", "solver": "OR-Tools SCIP/CBC"},
        "validation_9_baseline_comparison": {"exercised_module": "src.optimization.allocation_optimizer", "baseline": "fixed allocation to top potential HCPs"},
        "validation_10_what_if": {"exercised_module": "src.scenarios.what_if_engine", "type": "non-mutating simulation"},
        "validation_11_traceability": {"exercised_module": "src.services.new_medicine_service", "artifact": "end_to_end_trace.json"},
        "validation_12_feedback": {"exercised_module": "src.feedback.outcome_processor", "threshold": "MAPE > 0.25 AND N >= 50"}
    }
    with open(logs_dir / "validation_dependency_map.json", "w", encoding="utf-8") as f:
        json.dump(dep_map, f, indent=2)
        
    logger.info("Pre-flight inventory, dependency map, and run manifest created.")
    return preflight
