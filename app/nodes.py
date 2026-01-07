# app/nodes.py
import re
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from app.state import MedicalState
from app.config import MODEL_NAME, MODEL_TEMPERATURE, RISKY_TERMS

llm = ChatOpenAI(model=MODEL_NAME, temperature=MODEL_TEMPERATURE)

def triage_node(state: MedicalState):
    """
    Triagem com limpeza agressiva de pontuação.
    """
    last_message = state['messages'][-1].content
    
    triage_prompt = f"""
    Atue como Triagem. Analise: "{last_message}"
    
    1. Se for busca por PACIENTE (Nome ou ID), retorne APENAS o Nome/ID.
    2. Se for ESTATÍSTICA (média, lista), retorne "ALL_PATIENTS".
    3. Se for DÚVIDA GERAL, retorne "NO_SEARCH".
    
    Regra: NÃO coloque ponto final na resposta.
    """
    
    raw_response = llm.invoke(triage_prompt).content.strip().upper()
    
    # LIMPEZA REFORÇADA:
    # Remove prefixos numéricos (1.), aspas, labels (ID:) e pontuação final
    clean_key = re.sub(r'^\d+\.\s*', '', raw_response)
    clean_key = clean_key.replace('"', '').replace("ID:", "").strip(" .") # <--- O strip(" .") remove o ponto final!
    
    target_id = None
    if "NO_SEARCH" not in clean_key:
        target_id = "all_patients_data" if "ALL_PATIENTS" in clean_key else clean_key
        
    return {"patient_id": target_id}

# ... (O resto das funções generate_answer_node, etc. continuam iguais ao anterior)
def fetch_data_node(state: MedicalState):
    """(Inalterado) Busca os dados no JSON"""
    from tools.patient_db import fetch_patient_records
    target = state['patient_id']
    data = fetch_patient_records.invoke(target)
    return {"patient_data": data}

def generate_answer_node(state: MedicalState):
    """(Mesmo código formal da resposta anterior)"""
    patient_data = state.get('patient_data')
    
    if patient_data and "not found" not in patient_data.lower() and "error" not in patient_data.lower():
        system_prompt = f"""
        Você é um Sistema de Apoio à Decisão Clínica (SADC).
        FONTE DE VERDADE: {patient_data}
        Diretrizes: 
        1. Considere os dados acima como verdade absoluta.
        2. Tom formal e técnico.
        3. Ignore homônimos famosos.
        """
    elif patient_data and ("not found" in patient_data.lower() or "error" in patient_data.lower()):
        system_prompt = "Você é um SADC. Informe tecnicamente que o prontuário não foi localizado. Não alucine dados."
    else:
        system_prompt = "Você é um SADC. Forneça informações de protocolo médico genérico de forma técnica."

    prompt = [SystemMessage(content=system_prompt)] + state['messages']
    response = llm.invoke(prompt)
    
    return {"final_response": response.content}

def safety_check_node(state: MedicalState):
    """(Mesmo código formal da resposta anterior)"""
    text = state['final_response']
    safety_error = any(term in text.lower() for term in RISKY_TERMS)
    
    if safety_error:
        prefix = "**[BLOQUEIO DE SEGURANÇA]** O sistema não possui autonomia clínica para prescrições.\n\n"
        text = prefix + text
        
    disclaimer = "\n\n---\n*Nota de Auditoria: Resposta gerada por IA. Obrigatória validação médica.*"
    return {"final_response": text + disclaimer, "safety_error": safety_error}