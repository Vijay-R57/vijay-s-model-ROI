import os
import pickle
import numpy as np
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List, Tuple
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from src.config.config_loader import load_config
from src.features.medicine_features import construct_medicine_text_representation, build_medicine_text_corpus
from src.utils.logger import logger

class MedicineSimilarityEngine:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or load_config()
        self.model_name = self.config["similarity"]["embedding_model"]
        self.top_k = self.config["similarity"]["top_k"]
        self.threshold = self.config["similarity"]["similarity_threshold"]
        self.model_dir = Path("models/medicine_similarity")
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self._model = None
        self.medicine_ids = []
        self.embeddings = None
        self.medicines_df = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            logger.info(f"Loading SentenceTransformer model: {self.model_name}...")
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def fit_and_cache(self, medicines_df: pd.DataFrame):
        unique_meds = medicines_df.drop_duplicates(subset=["medicine_id"]).copy()
        logger.info(f"Generating SentenceTransformer embeddings for {len(unique_meds)} unique medicines...")
        self.medicines_df = unique_meds
        self.medicine_ids = unique_meds["medicine_id"].tolist()
        
        corpus = build_medicine_text_corpus(unique_meds)
        self.embeddings = self.model.encode(corpus, batch_size=256, show_progress_bar=False, normalize_embeddings=True)
        
        # Cache artifacts
        cache_data = {
            "medicine_ids": self.medicine_ids,
            "embeddings": self.embeddings,
            "medicines_df": self.medicines_df
        }
        cache_path = self.model_dir / "similarity_cache.pkl"
        with open(cache_path, "wb") as f:
            pickle.dump(cache_data, f)
            
        logger.info(f"Saved similarity embeddings cache to {cache_path}")

    def load_cache(self) -> bool:
        cache_path = self.model_dir / "similarity_cache.pkl"
        if not cache_path.exists():
            return False
        
        logger.info(f"Loading cached similarity embeddings from {cache_path}...")
        with open(cache_path, "rb") as f:
            cache_data = pickle.load(f)
            
        self.medicine_ids = cache_data["medicine_ids"]
        self.embeddings = cache_data["embeddings"]
        self.medicines_df = cache_data["medicines_df"]
        return True

    def get_top_k_similar(
        self,
        medicine_info: Dict[str, Any],
        top_k: int = None,
        threshold: float = None
    ) -> List[Dict[str, Any]]:
        k = top_k or self.top_k
        thresh = threshold or self.threshold
        
        if self.embeddings is None:
            if not self.load_cache():
                raise RuntimeError("Similarity engine cache not found. Run fit_and_cache first.")
                
        text = construct_medicine_text_representation(medicine_info)
        new_vec = self.model.encode([text], normalize_embeddings=True)
        
        # Calculate Cosine Similarity
        sim_scores = cosine_similarity(new_vec, self.embeddings)[0]
        
        # Sort indices descending
        sorted_indices = np.argsort(sim_scores)[::-1]
        
        results = []
        rank = 1
        for idx in sorted_indices:
            med_id = self.medicine_ids[idx]
            # Exclude self if same ID passed
            if med_id == medicine_info.get("medicine_id"):
                continue
                
            score = float(sim_scores[idx])
            med_row = self.medicines_df[self.medicines_df["medicine_id"] == med_id].iloc[0]
            
            results.append({
                "similar_medicine_id": med_id,
                "similar_medicine_name": med_row["medicine_name"],
                "similarity_score": score,
                "rank": rank,
                "passes_threshold": score >= thresh,
                "therapeutic_area": med_row["therapeutic_area"],
                "indication": med_row.get("indication", ""),
                "drug_class": med_row.get("drug_class", ""),
                "target_specialty": med_row.get("target_specialty", "")
            })
            rank += 1
            if len(results) >= k:
                break
                
        # Check cold-start threshold fallback
        above_thresh = [r for r in results if r["passes_threshold"]]
        if not above_thresh:
            logger.warning(f"No comparable medicine exceeded similarity threshold {thresh}. Low-confidence cold start.")
            
        return results
