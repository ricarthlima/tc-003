# app/logger.py
import logging
import os
from app.config import BASE_DIR

# Define onde o arquivo será salvo
LOG_FILE = BASE_DIR / "audit.log"

# Configuração do Logger
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE, encoding='utf-8'), # Salva em arquivo
        # logging.StreamHandler() # Se descomentar, sai no terminal também
    ]
)

logger = logging.getLogger("SADC_Audit")

def log_action(action: str, details: str):
    """Padroniza a mensagem de log"""
    logger.info(f"[{action.upper()}] {details}")