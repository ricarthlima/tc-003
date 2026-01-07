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
    """
    Remove acentos, pontuação e converte para minúsculas.
    Ex: "João da Silva." -> "joao da silva"
    """
    if not text: return ""
    # 1. Lowercase
    text = str(text).lower().strip()
    # 2. Remove pontuação (ex: o ponto final que a LLM coloca)
    text = text.translate(str.maketrans('', '', string.punctuation))
    # 3. Remove acentos (Normalização NFD)
    text = ''.join(c for c in unicodedata.normalize('NFD', text) if unicodedata.category(c) != 'Mn')
    return text

@tool
def fetch_patient_records(query: str) -> str:
    """
    Busca prontuários com tolerância a acentos e pontuação.
    """
    database = load_db()
    if "error" in database:
        return "ERROR: Database file could not be loaded."

    # Normaliza a query (ex: "Clara Nunes." vira "clara nunes")
    raw_query = str(query)
    clean_query = normalize_text(raw_query)

    # 1. Análise Global
    if "all_patients" in clean_query or "todos" in clean_query:
        return json.dumps(database)

    # 2. Busca por ID (Comparação exata da chave limpa vs ID limpo)
    # Primeiro tentamos direto na chave (rápido)
    if raw_query in database:
        return str(database[raw_query])
    
    # 3. Busca Varredura (ID ou Nome)
    results = []
    
    for pid, data in database.items():
        # Normaliza os dados do banco para comparar
        db_name_clean = normalize_text(data['name'])
        db_id_clean = normalize_text(pid)
        
        # Verifica se a query está no nome OU no ID
        # Ex: "clara" está em "clara nunes" -> Match
        if clean_query in db_name_clean or clean_query == db_id_clean:
            results.append(f"ID: {pid} | Dados: {str(data)}")

    if results:
        # Retorna o primeiro match (ou todos se houver homônimos)
        return "\n".join(results)
            
    return "Patient not found in database."