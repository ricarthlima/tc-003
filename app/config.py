# app/config.py
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Caminhos Base (Pathlib é mais seguro que os.path)
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data"
PATIENTS_DB_PATH = DATA_DIR / "patients.json"

# Configurações do Modelo
MODEL_NAME = os.getenv("MODEL_NAME", "gpt-3.5-turbo")
MODEL_TEMPERATURE = float(os.getenv("MODEL_TEMPERATURE", 0.0))

# Termos de Risco para Guardrails
RISKY_TERMS = [
    "tome", "beba", "injete", "prescrevo", "receito", 
    "suspenda", "dose", "compre", "use"
]