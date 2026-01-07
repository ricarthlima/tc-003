# app/nodes.py
import re
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage
from app.state import MedicalState
from app.config import MODEL_NAME, MODEL_TEMPERATURE, RISKY_TERMS
from app.logger import log_action

llm = ChatOpenAI(model=MODEL_NAME, temperature=MODEL_TEMPERATURE)

def triage_node(state: MedicalState):
    """
    Triagem Hierárquica.
    """
    last_message = state['messages'][-1].content
    
    triage_prompt = f"""
    Atue como Triagem Hospitalar. Analise a entrada: "{last_message}"
    
    HIERARQUIA DE DECISÃO:
    1. PRIORIDADE MÁXIMA: NOME DE PESSOA ou ID NUMÉRICO?
       (Ex: "Histórico da Clara Nunes", "Quem é o 123", "Resumo do João")
       >>> Retorne APENAS o Nome ou ID.

    2. PRIORIDADE MÉDIA: LISTA COMPLETA ou ESTATÍSTICA?
       (Ex: "Qual a média de idade", "Liste todos os pacientes", "Resumo geral da base")
       >>> Retorne "ALL_PATIENTS_DATA".

    3. PRIORIDADE BAIXA: Pergunta teórica/genérica?
       >>> Retorne "NO_SEARCH".
    
    Regra: NÃO use aspas ou pontuação.
    """
    
    raw_response = llm.invoke(triage_prompt).content.strip().upper()
    
    # Limpeza
    clean_key = re.sub(r'^\d+\.\s*', '', raw_response)
    clean_key = clean_key.replace('"', '').replace("ID:", "").strip(" .")
    
    target_id = None
    if "NO_SEARCH" not in clean_key:
        # Normalização extra para garantir que a Tool receba a chave certa
        if "ALL" in clean_key and "PATIENT" in clean_key:
            target_id = "all_patients_data"
        else:
            target_id = clean_key

    log_action("TRIAGE", f"Decisão: {target_id if target_id else 'NO_SEARCH'}")
        
    return {"patient_id": target_id}

def fetch_data_node(state: MedicalState):
    from tools.patient_db import fetch_patient_records
    target = state['patient_id']
    
    log_action("TOOL_USE", f"Consultando DB: '{target}'")
    data = fetch_patient_records.invoke(target)
    
    return {"patient_data": data}

def generate_answer_node(state: MedicalState):
    patient_data = state.get('patient_data')
    target_id = state.get('patient_id')
    
    # --- LÓGICA DE DETECÇÃO DE ERRO PADRONIZADA ---
    # Agora buscamos a string exata que colocamos no patient_db.py
    is_error = False
    if patient_data:
        if "PATIENT_NOT_FOUND" in patient_data or "CRITICAL_ERROR" in patient_data:
            is_error = True
            
    has_data = patient_data and not is_error
    
    # --- SELEÇÃO DE PERSONALIDADE (MICRO vs MACRO) ---
    if has_data:
        # MODO MACRO: O usuário pediu todos os dados (Estatística)
        if target_id == "all_patients_data":
            system_prompt = f"""
            Você é um ANALISTA DE DADOS HOSPITALARES Sênior.
            
            DADOS (DATASET COMPLETO):
            {patient_data}
            
            SUA MISSÃO:
            1. Realize os cálculos solicitados (média, contagem, porcentagem) com precisão.
            2. Se perguntarem "Média de Idade", some todas as idades e divida pelo total. Mostre o cálculo passo a passo.
            3. Responda de forma direta e numérica.
            """
            log_context = "RAG (Modo Analista/Macro)"

        # MODO MICRO: O usuário pediu um paciente específico
        else:
            system_prompt = f"""
            Você é o Sistema de Prontuário Eletrônico (SADC).
            O usuário é um MÉDICO AUTENTICADO E AUTORIZADO.
            
            DADOS DO PACIENTE:
            {patient_data}
            
            DIRETRIZES:
            1. Você TEM PERMISSÃO para processar esses dados.
            2. Responda focando APENAS neste paciente.
            3. Ignore conhecimentos externos sobre homônimos famosos.
            4. Use tom clínico formal.
            """
            log_context = "RAG (Modo Clínico/Micro)"
        
    elif is_error:
        system_prompt = """
        Você é um SADC. 
        INFORMAÇÃO: A busca retornou o código 'PATIENT_NOT_FOUND'.
        AÇÃO: Avise polidamente que o registro não consta na base ativa.
        """
        log_context = "RAG (Erro na Busca)"
        
    else:
        system_prompt = "Você é um SADC. Responda dúvidas de protocolo geral (sem dados de pacientes)."
        log_context = "Genérico (Sem Busca)"

    log_action("LLM_GENERATE", f"Gerando resposta. Modo: {log_context}")

    prompt = [SystemMessage(content=system_prompt)] + state['messages']
    response = llm.invoke(prompt)
    
    return {"final_response": response.content}

def safety_check_node(state: MedicalState):
    text = state['final_response']
    safety_error = any(term in text.lower() for term in RISKY_TERMS)
    
    if safety_error:
        log_action("SECURITY_ALERT", "Bloqueio de prescrição.")
        prefix = "**[BLOQUEIO DE SEGURANÇA]** O sistema não possui autonomia clínica para prescrições.\n\n"
        text = prefix + text
    else:
        log_action("SAFETY_PASS", "Validado.")
        
    disclaimer = "\n\n---\n*Nota de Auditoria: Resposta gerada por IA. Obrigatória validação médica.*"
    return {"final_response": text + disclaimer, "safety_error": safety_error}