# Data Quality Audit Report

## Summary Statistics
- **Locations Count**: 30
- **Hospitals Count**: 180
- **HCPs Count**: 5,000
- **Medicines Count**: 106,218
- **Historical Rx Records**: 235,000
- **Historical Sales Records**: 204,774
- **Sample Distribution Records**: 58,000

## Integrity Audit Checklist
- Primary Key Uniqueness (Locations, Hospitals, HCPs, Medicines, Rx): **PASSED**
- Foreign Key Constraints (HCP $\rightarrow$ Hospital, Rx $\rightarrow$ Medicine, Rx $\rightarrow$ HCP): **0 Broken Links Detected**
- Non-Negative Bounds (Rx, Sales, Samples): **0 Negative Bounds Detected**

## Distributions
- **Medicine Categories**: {'SPECIALIZED': 105646, 'GENERAL': 572}
- **Top HCP Specialties**: {'General Medicine': 845, 'Pediatrics': 434, 'Diabetology': 421, 'Gynecology': 373, 'Orthopedics': 364, 'Cardiology': 363, 'Dermatology': 337, 'ENT': 306, 'Pulmonology': 295, 'Urology': 269}
