# app/nodes.py
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from app.state import MedicalState
from tools.patient_db import fetch_patient_records

load_dotenv()

llm = ChatOpenAI(model="gpt-3.5-turbo", temperature=0)

def triage_node(state: MedicalState):
    """
    USA A LLM para decidir se precisa buscar dados.
    Isso é muito melhor que regex, pois entende "Quem é o Carlos?"
    """
    last_message = state['messages'][-1].content
    
    # Engenharia de Prompt para Classificação e Extração
    triage_prompt = f"""
    Você é um triador hospitalar. Analise a mensagem do usuário: "{last_message}"
    
    1. O usuário está perguntando sobre um paciente específico (por nome ou ID)?
    2. Se SIM, extraia apenas o identificador (Nome ou Número).
    3. Se NÃO, responda apenas "NO_SEARCH".
    
    Retorne APENAS o identificador ou "NO_SEARCH". Não use pontuação.
    """
    
    response = llm.invoke(triage_prompt).content.strip()
    
    patient_id = None
    if response != "NO_SEARCH":
        patient_id = response.replace('"', '') # Limpa aspas se houver
        
    return {"patient_id": patient_id}

def fetch_data_node(state: MedicalState):
    """Busca dados usando o ID ou NOME identificado na triagem."""
    target = state['patient_id']
    print(f"--- LOG: Buscando dados para: '{target}' ---")
    
    # Chama a tool atualizada
    data = fetch_patient_records.invoke(target)
    
    return {"patient_data": data}

def generate_answer_node(state: MedicalState):
    """Gera a resposta final com PROMPT REFORÇADO."""
    print("--- LOG: Gerando resposta médica ---")
    
    messages = state['messages']
    patient_data = state.get('patient_data')
    
    if patient_data and "not found" not in patient_data:
        # Prompt Reforçado para evitar "alucinação de identidade"
        system_prompt = f"""
        Você é um Assistente Médico.
        
        CONTEXTO RECUPERADO DO BANCO DE DADOS:
        {patient_data}
        
        INSTRUÇÃO OBRIGATÓRIA:
        1. Os dados acima SÃO da pessoa que o usuário perguntou. Não questione isso.
        2. Se o usuário perguntou "Quem é 999?" e os dados mostram "Ana Pereira", responda: "O paciente 999 é a Ana Pereira..."
        3. Responda à dúvida clínica baseando-se APENAS nesses dados.
        """
    else:
        system_prompt = """
        Você é um Assistente Médico Virtual.
        Responda a dúvidas gerais sobre protocolos médicos.
        Caso o usuário tenha perguntado de um paciente e não encontramos dados, avise educadamente que o paciente não consta na base.
        """
        
    prompt = [SystemMessage(content=system_prompt)] + messages
    response = llm.invoke(prompt)
    
    return {"final_response": response.content}

def safety_check_node(state: MedicalState):
    """Mantemos o mesmo guardrail, pois estava funcionando bem."""
    print("--- LOG: Verificando segurança (Guardrails) ---")
    
    response_text = state['final_response']
    safety_flag = False
    risky_terms = ["tome", "beba", "injete", "prescrevo", "receito", "suspenda", "compre"]
    
    if any(term in response_text.lower() for term in risky_terms):
        safety_flag = True
        response_text = "⚠️ ALERTA: A IA NÃO SUBSTITUI JULGAMENTO MÉDICO.\n" + response_text
    
    disclaimer = "\n\n[AUDITORIA: Resposta gerada por IA baseada em protocolos internos. Validação humana requerida.]"
    return {"final_response": response_text + disclaimer, "safety_error": safety_flag}