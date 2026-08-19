import json
import pandas as pd
from pathlib import Path
from typing import Dict, Any, List
from src.utils.logger import logger

class DataValidator:
    def __init__(self, output_dir: str = "data/processed"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def validate_dataset(self, dfs: Dict[str, pd.DataFrame]) -> Dict[str, Any]:
        logger.info("Executing automated data validation suite...")
        
        report = {
            "summary": {"total_checks": 0, "passed_checks": 0, "failed_checks": 0, "status": "PASSED"},
            "checks": []
        }
        
        def log_check(name: str, passed: bool, message: str):
            passed_bool = bool(passed)
            report["checks"].append({
                "check_name": name,
                "passed": passed_bool,
                "details": str(message)
            })
            report["summary"]["total_checks"] += 1
            if passed_bool:
                report["summary"]["passed_checks"] += 1
            else:
                report["summary"]["failed_checks"] += 1
                
        # Primary key checks
        log_check("PK Uniqueness: Location", dfs["locations"]["location_id"].is_unique, f"Unique locations: {dfs['locations']['location_id'].nunique()}/{len(dfs['locations'])}")
        log_check("PK Uniqueness: Hospital", dfs["hospitals"]["hospital_id"].is_unique, f"Unique hospitals: {dfs['hospitals']['hospital_id'].nunique()}/{len(dfs['hospitals'])}")
        log_check("PK Uniqueness: HCP", dfs["hcps"]["hcp_id"].is_unique, f"Unique HCPs: {dfs['hcps']['hcp_id'].nunique()}/{len(dfs['hcps'])}")
        log_check("PK Uniqueness: Medicine", dfs["medicines"]["medicine_id"].is_unique, f"Unique medicines: {dfs['medicines']['medicine_id'].nunique()}/{len(dfs['medicines'])}")
        log_check("PK Uniqueness: Rx", dfs["rx"]["rx_id"].is_unique, f"Unique Rx IDs: {dfs['rx']['rx_id'].nunique()}/{len(dfs['rx'])}")

        # Foreign Key Integrity Checks
        valid_locs = set(dfs["locations"]["location_id"])
        valid_hosps = set(dfs["hospitals"]["hospital_id"])
        valid_hcps = set(dfs["hcps"]["hcp_id"])
        valid_meds = set(dfs["medicines"]["medicine_id"])
        
        invalid_hcp_hosps = set(dfs["hcps"]["hospital_id"]) - valid_hosps
        log_check("FK Integrity: HCP -> Hospital", len(invalid_hcp_hosps) == 0, f"Invalid Hospital IDs in HCP master: {len(invalid_hcp_hosps)}")
        
        invalid_rx_hcps = set(dfs["rx"]["hcp_id"]) - valid_hcps
        log_check("FK Integrity: Historical Rx -> HCP", len(invalid_rx_hcps) == 0, f"Invalid HCP IDs in Rx: {len(invalid_rx_hcps)}")
        
        invalid_rx_meds = set(dfs["rx"]["medicine_id"]) - valid_meds
        log_check("FK Integrity: Historical Rx -> Medicine", len(invalid_rx_meds) == 0, f"Invalid Medicine IDs in Rx: {len(invalid_rx_meds)}")
        
        invalid_sales_meds = set(dfs["sales"]["medicine_id"]) - valid_meds
        log_check("FK Integrity: Historical Sales -> Medicine", len(invalid_sales_meds) == 0, f"Invalid Medicine IDs in Sales: {len(invalid_sales_meds)}")

        invalid_sample_hcps = set(dfs["samples"]["hcp_id"]) - valid_hcps
        log_check("FK Integrity: Sample Distribution -> HCP", len(invalid_sample_hcps) == 0, f"Invalid HCP IDs in Samples: {len(invalid_sample_hcps)}")

        # Numeric Sanity Checks
        negative_rx = (dfs["rx"]["rx_quantity"] < 0).sum()
        log_check("Numeric Validity: Non-Negative Rx Quantity", negative_rx == 0, f"Negative Rx count: {negative_rx}")

        negative_sales = (dfs["sales"]["units_sold"] < 0).sum()
        log_check("Numeric Validity: Non-Negative Sales Units", negative_sales == 0, f"Negative sales units: {negative_sales}")

        negative_samples = (dfs["samples"]["samples_distributed"] < 0).sum()
        log_check("Numeric Validity: Non-Negative Sample Distributed", negative_samples == 0, f"Negative samples: {negative_samples}")

        # Date Format & Range Validity
        null_rx_dates = dfs["rx"]["rx_date"].isnull().sum()
        log_check("Temporal Validity: Rx Dates Non-Null", null_rx_dates == 0, f"Null Rx dates: {null_rx_dates}")

        null_sales_dates = dfs["sales"]["sales_date"].isnull().sum()
        log_check("Temporal Validity: Sales Dates Non-Null", null_sales_dates == 0, f"Null Sales dates: {null_sales_dates}")

        if report["summary"]["failed_checks"] > 0:
            report["summary"]["status"] = "WARNING"

        # Save Report JSON
        json_path = self.output_dir / "data_quality_report.json"
        def _json_default(o):
            if hasattr(o, "item"):
                return o.item()
            if isinstance(o, (bool, int, float, str)):
                return o
            return str(o)

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=2, default=_json_default)
            
        # Save Report HTML
        html_path = self.output_dir / "data_quality_report.html"
        html_content = self.generate_html_report(report)
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(html_content)
            
        logger.info(f"Data validation complete: {report['summary']['passed_checks']}/{report['summary']['total_checks']} checks passed. Status: {report['summary']['status']}")
        return report

    def generate_html_report(self, report: Dict[str, Any]) -> str:
        rows = ""
        for check in report["checks"]:
            status_color = "#28a745" if check["passed"] else "#dc3545"
            status_text = "PASSED" if check["passed"] else "FAILED"
            rows += f"""
            <tr>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;">{check['check_name']}</td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd; color: {status_color}; font-weight: bold;">{status_text}</td>
                <td style="padding: 8px; border-bottom: 1px solid #ddd;">{check['details']}</td>
            </tr>
            """
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Data Quality Validation Report</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f8f9fa; }}
                .card {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
                h2 {{ color: #333; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th {{ background: #007bff; color: white; text-align: left; padding: 10px; }}
            </style>
        </head>
        <body>
            <div class="card">
                <h2>Antigravity Data Quality & Integrity Report</h2>
                <p><strong>Status:</strong> {report['summary']['status']}</p>
                <p><strong>Passed:</strong> {report['summary']['passed_checks']} / {report['summary']['total_checks']}</p>
                <table>
                    <thead>
                        <tr>
                            <th>Check Name</th>
                            <th>Status</th>
                            <th>Details</th>
                        </tr>
                    </thead>
                    <tbody>
                        {rows}
                    </tbody>
                </table>
            </div>
        </body>
        </html>
        """
        return html
