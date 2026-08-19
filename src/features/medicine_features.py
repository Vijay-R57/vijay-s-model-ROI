import pandas as pd
from typing import Dict, Any, List

def construct_medicine_text_representation(medicine_dict: Dict[str, Any]) -> str:
    """
    Constructs a deterministic canonical textual representation of a medicine
    from its metadata fields for Sentence Transformer embedding generation.
    """
    ta = str(medicine_dict.get("therapeutic_area", "")).strip()
    ind = str(medicine_dict.get("indication", "")).strip()
    dc = str(medicine_dict.get("drug_class", "")).strip()
    ai = str(medicine_dict.get("active_ingredient", "")).strip()
    ts = str(medicine_dict.get("target_specialty", "")).strip()
    df = str(medicine_dict.get("dosage_form", "")).strip()
    st = str(medicine_dict.get("strength", "")).strip()
    desc = str(medicine_dict.get("description", "")).strip()
    gn = str(medicine_dict.get("generic_name", "")).strip()
    
    text = (
        f"Therapeutic Area: {ta}. "
        f"Primary Indication: {ind}. "
        f"Target Medical Specialty: {ts}. "
        f"Drug Class: {dc}. "
        f"Active Ingredient: {ai}. "
        f"Dosage Form and Strength: {df} {st}."
    )
    return text

def build_medicine_text_corpus(medicines_df: pd.DataFrame) -> List[str]:
    corpus = []
    for _, row in medicines_df.iterrows():
        corpus.append(construct_medicine_text_representation(row.to_dict()))
    return corpus
