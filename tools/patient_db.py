# tools/patient_db.py
import json
import unicodedata
import string
from functools import lru_cache
from langchain_core.tools import tool
from app.config import PATIENTS_DB_PATH

@lru_cache(maxsize=1)
def load_db():
    try:
        if not PATIENTS_DB_PATH.exists():
            return {}
        with open(PATIENTS_DB_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        return {"error": str(e)}

def normalize_text(text: str) -> str:
    """Remove acentos e pontuação para facilitar a busca."""
    if not text: return ""
    text = str(text).lower().strip()
    text = text.translate(str.maketrans('', '', string.punctuation))
    text = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    return text

@tool
def fetch_patient_records(query: str) -> str:
    """
    Busca no banco de dados.
    CRÍTICO: Retorna códigos PADRONIZADOS (PATIENT_NOT_FOUND) para o nodes.py não se confundir.
    """
    database = load_db()
    if "error" in database:
        return "CRITICAL_ERROR: Database file could not be loaded."

    # Normalização
    raw_query = str(query)
    clean_query = normalize_text(raw_query)

    # --- LÓGICA MACRO (TODOS OS PACIENTES) ---
    # Aceita a chave exata que vem da triagem OU termos comuns
    if raw_query == "all_patients_data" or "all_patients" in clean_query:
        return json.dumps(database)

    # --- LÓGICA MICRO (PACIENTE ESPECÍFICO) ---
    # 1. Busca por ID Exato (Rápida)
    if raw_query in database:
        return str(database[raw_query])
    
    # 2. Busca por Nome (Fuzzy)
    results = []
    for pid, data in database.items():
        db_name = normalize_text(data['name'])
        db_id = normalize_text(pid)
        
        # Verifica se o termo de busca está no nome ou ID
        if clean_query in db_name or clean_query == db_id:
            results.append(f"ID: {pid} | Dados: {str(data)}")

    if results:
        return "\n".join(results)
            
    # MENSAGEM DE ERRO PADRÃO (O nodes.py procura por esta string EXATA)
    return "PATIENT_NOT_FOUND"