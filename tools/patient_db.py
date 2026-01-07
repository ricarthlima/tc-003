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
    """Limpeza agressiva de texto."""
    if not text: return ""
    # Remove prefixos comuns que a LLM pode alucinar
    clean = str(text).upper().replace("ID ", "").replace("NOME ", "").replace("PACIENTE ", "").strip()
    
    # Remove pontuação e acentos
    clean = clean.translate(str.maketrans('', '', string.punctuation))
    clean = ''.join(c for c in unicodedata.normalize('NFD', clean) if unicodedata.category(c) != 'Mn')
    return clean.lower()

@tool
def fetch_patient_records(query: str) -> str:
    """
    Busca no banco de dados com tratamento de erro.
    """
    database = load_db()
    if "error" in database:
        return "CRITICAL_ERROR: Database file error."

    raw_query = str(query)
    clean_query = normalize_text(raw_query)

    # 1. Macro (Todos)
    if raw_query == "all_patients_data" or "all_patients" in clean_query:
        return json.dumps(database)

    # 2. Busca Exata (ID)
    if raw_query in database:
        return str(database[raw_query])
    
    # 3. Busca Fuzzy (Nome ou ID limpo)
    results = []
    for pid, data in database.items():
        db_name = normalize_text(data['name'])
        db_id = normalize_text(pid)
        
        # Verifica match parcial no nome ou exato no ID
        if clean_query in db_name or clean_query == db_id:
            results.append(f"ID: {pid} | Dados: {str(data)}")

    if results:
        return "\n".join(results)
            
    return "PATIENT_NOT_FOUND"