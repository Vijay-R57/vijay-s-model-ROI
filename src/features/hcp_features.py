import pandas as pd
import numpy as np
from typing import Dict, Any, List
from src.config.config_loader import load_config
from src.utils.logger import logger

# Specialties that are inherently broad/primary-care and accept cross-specialty drugs
GENERAL_PRACTICE_SPECIALTIES = {
    "general medicine", "general practice", "family medicine",
    "internal medicine", "primary care"
}

# Therapeutic areas that require strict specialty targeting
SPECIALIZED_THERAPEUTIC_AREAS = {
    "cardiology", "oncology", "neurology", "psychiatry", "dermatology",
    "orthopedics", "ophthalmology", "gastroenterology", "endocrinology",
    "pulmonology", "rheumatology", "nephrology", "urology", "gynecology",
    "pediatrics", "hematology", "infectious disease", "allergy", "immunology"
}


class HCPEligibilityEngine:
    def __init__(self, hcp_df: pd.DataFrame):
        self.hcp_df = hcp_df.copy()

    def get_eligible_hcps(
        self,
        medicine_info: Dict[str, Any],
        location_id: str = None
    ) -> pd.DataFrame:
        """
        Filters HCP master dataset to find eligible HCPs based on medicine category,
        target specialties, active status, and optional location constraint.

        REMEDIATION RULES (v1.1):
        --------------------------
        Rule 1 — Strict Specialty Filtering:
            When target_specialty is specified (non-empty), ALWAYS hard-filter the
            candidate pool to ONLY doctors whose specialty matches the target.
            This applies regardless of medicine_category. No cross-specialty leakage.

        Rule 2 — Auto-Promote to SPECIALIZED:
            When target_specialty is specified and the therapeutic_area maps to a
            known specialized area, medicine_category is treated as SPECIALIZED
            automatically, even if not explicitly passed by the caller.

        Rule 3 — General Medicine / GP Inclusion:
            "General Medicine", "General Practice", "Family Medicine" and
            "Internal Medicine" HCPs are always included in the eligible pool
            regardless of the target specialty, because GPs prescribe across areas.
        """
        filtered = self.hcp_df[self.hcp_df["status"] == "ACTIVE"].copy()

        if location_id:
            filtered = filtered[filtered["location_id"] == location_id]

        target_spec_raw = str(medicine_info.get("target_specialty", "")).strip()
        therapeutic_area = str(medicine_info.get("therapeutic_area", "")).strip().lower()
        med_category = str(medicine_info.get("medicine_category", "GENERAL")).upper()

        # --- REMEDIATION RULE 2: Auto-promote to SPECIALIZED ---
        if target_spec_raw and therapeutic_area in SPECIALIZED_THERAPEUTIC_AREAS:
            med_category = "SPECIALIZED"
            logger.info(
                f"[HCPEligibility] Auto-promoted to SPECIALIZED "
                f"for therapeutic area '{therapeutic_area}'"
            )

        # --- REMEDIATION RULE 1: Strict Hard Filtering ---
        # Always apply specialty filter when target_specialty is given,
        # regardless of medicine_category.
        if target_spec_raw:
            target_specs = [s.strip().lower() for s in target_spec_raw.split(",") if s.strip()]

            def matches_specialty(row):
                hcp_spec = str(row.get("specialty", "")).strip().lower()
                hcp_sub = str(row.get("sub_specialty", "")).strip().lower()
                # Rule 3: Always include GPs/GMs
                if (hcp_spec in GENERAL_PRACTICE_SPECIALTIES
                        or hcp_sub in GENERAL_PRACTICE_SPECIALTIES):
                    return True
                # Strict match against any of the target specialties
                return any(ts in hcp_spec or ts in hcp_sub for ts in target_specs)

            before_count = len(filtered)
            eligible_mask = filtered.apply(matches_specialty, axis=1)
            filtered = filtered[eligible_mask]
            after_count = len(filtered)

            logger.info(
                f"[HCPEligibility] Strict specialty filter applied: "
                f"{before_count} -> {after_count} HCPs "
                f"(target specialties: {target_specs})"
            )
        else:
            logger.info(
                "[HCPEligibility] No target_specialty specified — "
                "all ACTIVE HCPs eligible (GENERAL mode)."
            )

        return filtered


class HCPPotentialEngine:
    def __init__(self, rx_df: pd.DataFrame, config: Dict[str, Any] = None):
        self.rx_df = rx_df.copy()
        self.config = config or load_config()
        self.weights = self.config["hcp"]["potential_weights"]

    def calculate_potential_scores(
        self,
        hcps_df: pd.DataFrame,
        medicine_info: Dict[str, Any],
        comparable_med_ids: List[str] = None
    ) -> pd.DataFrame:
        """
        Calculates medicine-specific potential scores (0-100) for each HCP.

        REMEDIATION RULE 2 (v1.1) — Near-Zero Non-Specialty Relevance Penalty:
            Non-matching specialties now receive relevance = 0.02 (near-zero)
            instead of 0.40, ensuring high patient volume cannot override
            clinical specialty alignment in the composite score.

        Relevance tiers:
            1.00 — Primary specialty exact match with target
            0.80 — Sub-specialty match
            0.60 — General Practitioner / General Medicine (always relevant)
            0.02 — Non-matching specialty (near-zero penalty)
        """
        if hcps_df.empty:
            return pd.DataFrame()

        df = hcps_df.copy()
        med_id = medicine_info.get("medicine_id", "NEW_MED")
        target_spec_raw = str(medicine_info.get("target_specialty", "")).strip().lower()
        target_specs = [s.strip() for s in target_spec_raw.split(",") if s.strip()]

        # Calculate recent Rx volume per HCP for target medicine or comparable medicines
        target_meds = [med_id]
        if comparable_med_ids:
            target_meds.extend(comparable_med_ids)

        rx_sub = self.rx_df[self.rx_df["medicine_id"].isin(target_meds)].copy()

        if not rx_sub.empty:
            rx_sub["period"] = pd.to_datetime(rx_sub["rx_date"]).dt.to_period("M").astype(str)
            periods = sorted(rx_sub["period"].unique())
            recent_periods = periods[-3:] if len(periods) >= 3 else periods

            recent_rx = (
                rx_sub[rx_sub["period"].isin(recent_periods)]
                .groupby("hcp_id")["rx_quantity"].sum().to_dict()
            )

            # Growth calculation
            if len(periods) >= 6:
                early_periods = periods[-6:-3]
                early_rx = (
                    rx_sub[rx_sub["period"].isin(early_periods)]
                    .groupby("hcp_id")["rx_quantity"].sum().to_dict()
                )
            else:
                early_rx = {}

            consistency_map = rx_sub.groupby("hcp_id")["period"].nunique().to_dict()
            max_periods = max(len(periods), 1)
        else:
            recent_rx = {}
            early_rx = {}
            consistency_map = {}
            max_periods = 1

        # Extract features
        current_rx_vals = []
        growth_vals = []
        patient_vol_vals = []
        relevance_vals = []
        consistency_vals = []

        for _, row in df.iterrows():
            hid = row["hcp_id"]

            c_rx = float(recent_rx.get(hid, 0))
            e_rx = float(early_rx.get(hid, 0))

            # Growth
            growth = (c_rx - e_rx) / (e_rx + 1.0)

            p_vol = float(row.get("patient_volume_monthly", 0))

            # --- REMEDIATION RULE 2: Near-Zero Non-Specialty Relevance ---
            h_spec = str(row.get("specialty", "")).strip().lower()
            h_sub = str(row.get("sub_specialty", "")).strip().lower()

            if target_specs:
                if any(ts in h_spec for ts in target_specs):
                    rel = 1.00   # Exact primary specialty match
                elif any(ts in h_sub for ts in target_specs):
                    rel = 0.80   # Sub-specialty match
                elif (h_spec in GENERAL_PRACTICE_SPECIALTIES
                      or h_sub in GENERAL_PRACTICE_SPECIALTIES):
                    rel = 0.60   # GP/GM always moderately relevant
                else:
                    rel = 0.02   # REMEDIATION: was 0.40 — now near-zero non-match penalty
            else:
                # No target specialty — treat all as equally relevant
                rel = 0.60

            cons = float(consistency_map.get(hid, 0)) / max_periods

            current_rx_vals.append(c_rx)
            growth_vals.append(growth)
            patient_vol_vals.append(p_vol)
            relevance_vals.append(rel)
            consistency_vals.append(cons)

        # Min-Max Normalization
        def norm(arr):
            arr = np.array(arr, dtype=float)
            min_v, max_v = arr.min(), arr.max()
            if max_v == min_v:
                return np.ones_like(arr) * 0.5
            return (arr - min_v) / (max_v - min_v)

        norm_crx = norm(current_rx_vals)
        norm_grw = norm(growth_vals)
        norm_pvol = norm(patient_vol_vals)
        # Do NOT normalize relevance — preserve the 0.02 penalty as-is
        norm_rel = np.array(relevance_vals)
        norm_cons = np.array(consistency_vals)

        w = self.weights
        composite_score = (
            w["current_rx"] * norm_crx +
            w["rx_growth"] * norm_grw +
            w["patient_volume"] * norm_pvol +
            w["product_relevance"] * norm_rel +
            w["rx_consistency"] * norm_cons
        ) * 100.0

        df["medicine_id"] = med_id
        df["hcp_potential_score"] = np.round(composite_score, 2)
        df["current_rx_norm"] = np.round(norm_crx, 3)
        df["rx_growth_norm"] = np.round(norm_grw, 3)
        df["patient_vol_norm"] = np.round(norm_pvol, 3)
        df["specialty_relevance_score"] = np.round(norm_rel, 3)

        return df
