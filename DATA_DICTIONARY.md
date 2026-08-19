# Data Dictionary — Antigravity Pharmaceutical System

## 1. Raw Datasets (`data/raw/`)

### `01_location_master.csv`
- `location_id` (PK): Unique zone identifier (e.g. ZN001).
- `location_name`: Name of location zone.
- `state_name`, `city_name`: Geographic location details.
- `population_density_index`, `healthcare_density_index`: Demographics & healthcare indices.

### `02_hospital_master.csv`
- `hospital_id` (PK): Unique hospital identifier (e.g. HOS0001).
- `hospital_name`, `hospital_type`: Name and tier type.
- `location_id` (FK): Reference to `location_master`.
- `bed_count`, `patient_volume_monthly`: Facility capacity metrics.

### `03_hcp_master.csv`
- `hcp_id` (PK): Unique HCP identifier (e.g. HCP00001).
- `specialty`, `sub_specialty`: Medical field of practice.
- `hospital_id` (FK), `location_id` (FK): Hospital & zone mapping.
- `patient_volume_monthly`, `consultation_volume_monthly`: Activity volume metrics.

### `04-_medicine_master.csv`
- `medicine_id` (PK): Unique medicine identifier (e.g. MED001).
- `therapeutic_area`, `indication`, `drug_class`, `active_ingredient`, `target_specialty`: Clinical specifications.
- `dosage_form`, `strength`, `description`: Physical product details.
- `medicine_category`: `GENERAL` or `SPECIALIZED`.
- `unit_price`, `sample_unit_cost`: Financial metrics.

### `05_historical_rx.csv`
- `rx_id` (PK): Unique prescription transaction ID.
- `rx_date`: Date of transaction (YYYY-MM-DD).
- `hcp_id` (FK), `medicine_id` (FK), `location_id` (FK): Relational keys.
- `rx_quantity`, `new_rx_count`, `repeat_rx_count`: Prescription metrics.

### `06_historical_sales.csv`
- `sales_id` (PK): Unique sales record ID.
- `sales_date`: Transaction date (YYYY-MM-DD).
- `medicine_id` (FK), `location_id` (FK): Relational keys.
- `units_sold`, `sales_value`: Commercial sales volume & revenue.

### `07_sample_distribution_history.csv`
- `distribution_id` (PK): Sample distribution transaction ID.
- `distribution_date`: Date samples distributed.
- `hcp_id` (FK), `medicine_id` (FK): Relational keys.
- `samples_allocated`, `samples_distributed`: Sample quantity metrics.
