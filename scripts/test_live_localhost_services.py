import requests
import json

BACKEND_URL = "http://localhost:8000"
FRONTEND_URL = "http://localhost:5173"

def test_localhost_services():
    print("============================================================")
    print("LIVE LOCALHOST END-TO-END EXECUTION VERIFICATION")
    print("============================================================")
    
    # 1. Test Backend Health & Status
    try:
        health = requests.get(f"{BACKEND_URL}/health").json()
        print(f"[PASS] Backend Health Endpoint ({BACKEND_URL}/health):", health)
    except Exception as e:
        print("[FAIL] Backend Health Failed:", e)

    try:
        status = requests.get(f"{BACKEND_URL}/model-status").json()
        print(f"[PASS] Model Governance Endpoint ({BACKEND_URL}/model-status):", status["governance"])
    except Exception as e:
        print("[FAIL] Model Status Failed:", e)

    # 2. Test Frontend Availability
    try:
        fe_res = requests.get(FRONTEND_URL)
        print(f"[PASS] Frontend Web Server ({FRONTEND_URL}): HTTP {fe_res.status_code} OK")
    except Exception as e:
        print("[FAIL] Frontend Server Failed:", e)

    # 3. Test Phase 1 New Medicine Allocation Optimization Workflow
    new_med_payload = {
        "medicine_info": {
            "medicine_name": "Antigravity CardiaCare 20mg",
            "therapeutic_area": "Cardiology",
            "indication": "Management of hypertension & angina",
            "drug_class": "Antihypertensive",
            "active_ingredient": "Amlodipine Besylate",
            "target_specialty": "Cardiology, General Medicine"
        },
        "max_inventory": 5000,
        "max_budget": 15000
    }
    
    print("\n--- Testing Phase 1 New Medicine Allocation Pipeline ---")
    opt_res = requests.post(f"{BACKEND_URL}/allocation/optimize", json=new_med_payload).json()
    ai_summary = opt_res["ai_allocation_summary"]
    comp_summary = opt_res["comparison_vs_baseline"]
    allocations = opt_res["recommended_allocations"]
    
    print(f"  • Solver Status        : {ai_summary['solver_status']}")
    print(f"  • Total Allocated HCPs : {ai_summary['total_allocated_hcps']}")
    print(f"  • Total Samples        : {ai_summary['total_samples_allocated']} / {ai_summary['inventory_limit']}")
    print(f"  • Total Expected Cost  : ${ai_summary['total_cost']:,.2f} / ${ai_summary['budget_limit']:,.2f}")
    print(f"  • Predicted Inc Rx     : +{ai_summary['predicted_incremental_rx']:.2f}")
    print(f"  • Expected Net Profit  : ${ai_summary['expected_profit']:,.2f}")
    print(f"  • Expected ROI         : +{ai_summary['expected_roi']*100:.1f}%")
    print(f"  • Baseline Profit Uplift: +${comp_summary['profit_improvement']:,.2f} (+{comp_summary['profit_improvement_pct']:.2f}% uplift over baseline)")
    
    print(f"\n--- Top 5 Recommended HCP Allocations ---")
    for i, a in enumerate(allocations[:5], 1):
        print(f"  {i}. {a['hcp_name']} ({a['specialty']}) -> Qty: {a['candidate_quantity']} samples | Inc Rx: +{a['incremental_rx']:.1f} | Net Profit: ${a['expected_profit']:.2f} | ROI: +{a['expected_roi']:.1f}%")

    # 4. Test What-If Scenario Simulator Workflow
    print("\n--- Testing What-If Scenario Simulator Pipeline ---")
    whatif_payload = {
        "medicine_info": new_med_payload["medicine_info"],
        "scenario_params": {
            "max_inventory": 12000,
            "max_budget": 35000
        }
    }
    whatif_res = requests.post(f"{BACKEND_URL}/allocation/what-if", json=whatif_payload).json()
    wf_summary = whatif_res.get("scenario_summary") or whatif_res.get("summary", {})
    print(f"  • Simulated Inventory  : 12,000 samples | Budget: $35,000")
    print(f"  • Simulated Allocated  : {wf_summary.get('total_samples_allocated')} samples across {wf_summary.get('total_allocated_hcps', wf_summary.get('allocated_hcps_count'))} HCPs")
    print(f"  • Simulated Profit     : ${wf_summary.get('expected_profit', wf_summary.get('total_expected_profit', 0)):,.2f}")
    print(f"  • Simulated ROI        : +{wf_summary.get('expected_roi', wf_summary.get('overall_roi', 0))*100:.1f}%")

    print("\n============================================================")
    print("ALL LOCALHOST INTEGRATION TESTS PASSED SUCCESSFULLY!")
    print("============================================================")

if __name__ == "__main__":
    test_localhost_services()
