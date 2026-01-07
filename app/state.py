# app/state.py
import operator
from typing import Annotated, List, TypedDict, Optional

class MedicalState(TypedDict):
    # Armazena o histórico da conversa. O operator.add anexa novas mensagens.
    messages: Annotated[List[str], operator.add]
    
    # Armazena o ID, Nome ou a chave 'all_patients_data' identificada
    patient_id: Optional[str]
    
    # Armazena os dados recuperados (um paciente ou o JSON completo)
    patient_data: Optional[str]
    
    # Resposta final da LLM
    final_response: Optional[str]
    
    # Indica se houve violação de segurança
    safety_error: Optional[bool]