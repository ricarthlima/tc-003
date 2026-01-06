# tools/patient_db.py
import json
import os
from langchain_core.tools import tool

@tool
def fetch_patient_records(query: str) -> str:
    """
    Busca prontuários por ID (ex: "123") OU por NOME (ex: "Carlos Souza").
    """
    query_str = str(query).strip().lower()
    
    # Caminho do arquivo
    base_path = os.path.dirname(os.path.dirname(__file__))
    db_path = os.path.join(base_path, 'data', 'patients.json')
    
    try:
        with open(db_path, 'r', encoding='utf-8') as f:
            database = json.load(f)
            
        # 1. Tentativa direta por ID (Chave do JSON)
        if query_str in database:
            return str(database[query_str])
            
        # 2. Tentativa por busca de nome (Varredura)
        for pid, data in database.items():
            if query_str in data['name'].lower():
                # Retornamos o ID junto para o contexto ficar claro
                return f"ID: {pid} | Dados: {str(data)}"
                
        return "Patient not found in the database. (Paciente não encontrado)."
            
    except FileNotFoundError:
        return "ERROR: Database connection failed."