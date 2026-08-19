import os
from pathlib import Path
from sqlalchemy import (
    create_engine, Column, String, Integer, Float, Boolean, DateTime, Text, ForeignKey
)
from sqlalchemy.orm import declarative_base, sessionmaker
from src.config.config_loader import load_config
from src.utils.logger import logger

Base = declarative_base()

class LocationModel(Base):
    __tablename__ = "locations"
    location_id = Column(String, primary_key=True)
    location_name = Column(String, nullable=False)
    location_type = Column(String)
    state_code = Column(String)
    city_name = Column(String)
    state_name = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    population_density_index = Column(Float)
    healthcare_density_index = Column(Float)
    status = Column(String, default="ACTIVE")

class HospitalModel(Base):
    __tablename__ = "hospitals"
    hospital_id = Column(String, primary_key=True)
    hospital_name = Column(String, nullable=False)
    hospital_type = Column(String)
    location_id = Column(String, ForeignKey("locations.location_id"))
    hospital_tier = Column(String)
    bed_count = Column(Integer)
    patient_volume_monthly = Column(Integer)
    specialty_count = Column(Integer)
    status = Column(String, default="ACTIVE")

class HCPModel(Base):
    __tablename__ = "hcps"
    hcp_id = Column(String, primary_key=True)
    hcp_name = Column(String, nullable=False)
    specialty = Column(String, nullable=False)
    sub_specialty = Column(String)
    hospital_id = Column(String, ForeignKey("hospitals.hospital_id"))
    location_id = Column(String, ForeignKey("locations.location_id"))
    experience_years = Column(Integer)
    patient_volume_monthly = Column(Integer)
    consultation_volume_monthly = Column(Integer)
    status = Column(String, default="ACTIVE")

class MedicineModel(Base):
    __tablename__ = "medicines"
    medicine_id = Column(String, primary_key=True)
    medicine_name = Column(String, nullable=False)
    therapeutic_area = Column(String, nullable=False)
    indication = Column(String)
    active_ingredient = Column(String)
    drug_class = Column(String)
    dosage_form = Column(String)
    strength = Column(String)
    generic_name = Column(String)
    brand_name = Column(String)
    target_specialty = Column(String)
    description = Column(Text)
    medicine_category = Column(String) # GENERAL or SPECIAL
    launch_date = Column(String)
    unit_price = Column(Float)
    sample_unit_cost = Column(Float)
    status = Column(String, default="ACTIVE")

class HistoricalRxModel(Base):
    __tablename__ = "historical_rx"
    rx_id = Column(String, primary_key=True)
    rx_date = Column(String, nullable=False)
    hcp_id = Column(String, ForeignKey("hcps.hcp_id"))
    medicine_id = Column(String, ForeignKey("medicines.medicine_id"))
    hospital_id = Column(String)
    location_id = Column(String, ForeignKey("locations.location_id"))
    rx_quantity = Column(Integer)
    patient_count = Column(Integer)
    new_rx_count = Column(Integer)
    repeat_rx_count = Column(Integer)

class HistoricalSalesModel(Base):
    __tablename__ = "historical_sales"
    sales_id = Column(String, primary_key=True)
    sales_date = Column(String, nullable=False)
    medicine_id = Column(String, ForeignKey("medicines.medicine_id"))
    hospital_id = Column(String)
    location_id = Column(String, ForeignKey("locations.location_id"))
    units_sold = Column(Integer)
    sales_value = Column(Float)
    inventory_available = Column(Integer)
    stockout_flag = Column(Boolean)

class SampleDistributionModel(Base):
    __tablename__ = "sample_distribution_history"
    distribution_id = Column(String, primary_key=True)
    distribution_date = Column(String, nullable=False)
    allocation_id = Column(String)
    hcp_id = Column(String, ForeignKey("hcps.hcp_id"))
    medicine_id = Column(String, ForeignKey("medicines.medicine_id"))
    hospital_id = Column(String)
    location_id = Column(String, ForeignKey("locations.location_id"))
    samples_allocated = Column(Integer)
    samples_distributed = Column(Integer)
    distribution_status = Column(String)

class AllocationPlanModel(Base):
    __tablename__ = "allocation_plans"
    allocation_id = Column(String, primary_key=True)
    medicine_id = Column(String, nullable=False)
    location_id = Column(String, nullable=False)
    hcp_id = Column(String, nullable=False)
    period = Column(String, nullable=False)
    recommended_quantity = Column(Integer, nullable=False)
    approved_quantity = Column(Integer)
    actual_quantity = Column(Integer)
    predicted_rx = Column(Float)
    incremental_rx = Column(Float)
    predicted_revenue = Column(Float)
    expected_profit = Column(Float)
    predicted_roi = Column(Float)
    model_version = Column(String)
    status = Column(String, default="RECOMMENDED") # RECOMMENDED, APPROVED, EXECUTED
    created_at = Column(String)

class DatabaseManager:
    def __init__(self, db_url: str = None):
        config = load_config()
        self.db_url = db_url or config["paths"]["db_url"]
        
        # Ensure database directory exists for sqlite
        if self.db_url.startswith("sqlite:///"):
            db_path = Path(self.db_url.replace("sqlite:///", ""))
            db_path.parent.mkdir(parents=True, exist_ok=True)
            
        self.engine = create_engine(self.db_url, echo=False)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
    def create_tables(self):
        logger.info(f"Creating database tables in {self.db_url}...")
        Base.metadata.create_all(bind=self.engine)
        
    def get_session(self):
        return self.SessionLocal()
