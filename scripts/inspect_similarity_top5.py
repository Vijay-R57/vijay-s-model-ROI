import sys
import json
import numpy as np
import pandas as pd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.data.ingestion import RawDataIngestion
from src.data.preprocessing import DataPreprocessor
from src.models.similarity_engine import MedicineSimilarityEngine

def main():
    print("=" * 80)
    print("PRIORITY 4: SIMILARITY ENGINE TOP-5 METADATA MATCH INSPECTION")
    print("=" * 80)
    
    # 1. Ingest & Load Medicines
    ingestion = RawDataIngestion()
    raw_dfs = ingestion.load_all_raw_data()
    preprocessor = DataPreprocessor()
    dfs = preprocessor.preprocess_and_load(raw_dfs)
    
    meds_df = dfs["medicines"].drop_duplicates("medicine_id").copy()
    
    # Fit / Load Similarity Engine
    sim_engine = MedicineSimilarityEngine()
    sim_engine.fit_and_cache(meds_df)
    
    # 2. Select 5 Representative Query Medicines across distinct Therapeutic Areas
    # Search candidates matching keywords or select diverse medicines
    query_targets = []
    
    tas = meds_df["therapeutic_area"].dropna().unique()
    print(f"\nDiscovered {len(tas)} distinct Therapeutic Areas in dataset: {list(tas[:10])}")
    
    # Pick 5 medicines with distinct Therapeutic Areas
    selected_med_ids = []
    for ta in tas:
        sub = meds_df[meds_df["therapeutic_area"] == ta]
        if not sub.empty and len(selected_med_ids) < 5:
            selected_med_ids.append(sub.iloc[0]["medicine_id"])
            
    print(f"\nSelected 5 Query Medicine IDs: {selected_med_ids}\n")
    
    for i, q_id in enumerate(selected_med_ids, 1):
        q_row = meds_df[meds_df["medicine_id"] == q_id].iloc[0].to_dict()
        q_name = q_row.get("brand_name", q_id)
        q_ta = q_row.get("therapeutic_area", "N/A")
        q_spec = q_row.get("target_specialty", "N/A")
        q_ind = q_row.get("indication", "N/A")
        q_class = q_row.get("drug_class", "N/A")
        
        top_k = sim_engine.get_top_k_similar(q_row, top_k=5, threshold=0.0)
        
        print("-" * 80)
        print(f"QUERY #{i}: [{q_id}] {q_name}")
        print(f"  Therapeutic Area: {q_ta} | Target Specialty: {q_spec}")
        print(f"  Indication: {q_ind} | Drug Class: {q_class}")
        print("-" * 80)
        print(f"  {'Rank':4s} | {'Score':6s} | {'Med ID':8s} | {'Brand Name':20s} | {'Therapeutic Area':20s} | {'Target Specialty':15s}")
        print("  " + "-" * 80)
        
        for rank, match in enumerate(top_k, 1):
            m_id = match.get("similar_medicine_id", "N/A")
            m_name = str(match.get("similar_medicine_name", m_id))[:20]
            score = match.get("similarity_score", 0.0)
            m_ta = str(match.get("therapeutic_area", "N/A"))[:20]
            m_spec = str(match.get("target_specialty", "N/A"))[:15]
                
            print(f"  #{rank:<3d} | {score:.4f} | {m_id:8s} | {m_name:20s} | {m_ta:20s} | {m_spec:15s}")
        print("\n")

    print("=" * 80)

if __name__ == "__main__":
    main()
