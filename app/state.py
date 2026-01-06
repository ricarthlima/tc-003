import operator
from typing import Annotated, List, TypedDict, Optional

# TypedDict garante a tipagem dos dados que fluem pelo grafo (Graph)
class MedicalState(TypedDict):
    # 'messages' armazena o histórico da conversa.
    # O operator.add instrui o LangGraph a ADICIONAR novas mensagens à lista,
    # em vez de substituir as antigas.
    messages: Annotated[List[str], operator.add]
    
    # Armazena o ID do paciente identificado na conversa (ex: "123")
    patient_id: Optional[str]
    
    # Armazena os dados brutos (JSON) recuperados do "banco de dados"
    patient_data: Optional[str]
    
    # Armazena a resposta final gerada pela LLM antes de enviar ao usuário
    final_response: Optional[str]
    
    # Flag (Booleano) para indicar se a resposta falhou na verificação de segurança (Guardrails)
    safety_error: Optional[bool]