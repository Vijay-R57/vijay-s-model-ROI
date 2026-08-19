import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.train_similarity import train_similarity
from scripts.train_demand import train_demand
from scripts.train_rx_response import train_rx_response
from src.utils.logger import logger

def train_all():
    logger.info("==========================================")
    logger.info("   Starting Full ML Model Training Orchestration")
    logger.info("==========================================")
    
    train_similarity()
    train_demand()
    train_rx_response()
    
    logger.info("==========================================")
    logger.info("   Full ML Model Training Completed Successfully")
    logger.info("==========================================")

if __name__ == "__main__":
    train_all()
