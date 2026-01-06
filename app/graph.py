from langgraph.graph import StateGraph, END
from app.state import MedicalState
from app.nodes import (
    triage_node,
    fetch_data_node,
    generate_answer_node,
    safety_check_node
)

# 1. Função de Decisão (Router)
def route_step(state: MedicalState):
    """
    Decide o próximo passo baseado no resultado da triagem.
    Se temos um ID de paciente, buscamos os dados.
    Caso contrário, geramos uma resposta genérica.
    """
    if state.get('patient_id'):
        return "fetch_data"
    return "generate_answer"

# 2. Inicialização do Grafo
# Passamos o MedicalState para que o grafo saiba a estrutura dos dados
workflow = StateGraph(MedicalState)

# 3. Adicionando os Nós (Nodes)
# Cada nó é uma etapa do nosso processo
workflow.add_node("triage", triage_node)
workflow.add_node("fetch_data", fetch_data_node)
workflow.add_node("generate_answer", generate_answer_node)
workflow.add_node("safety_check", safety_check_node)

# 4. Definindo o Ponto de Entrada (Entry Point)
# Todo fluxo começa pela Triagem
workflow.set_entry_point("triage")

# 5. Adicionando Arestas Condicionais (Conditional Edges)
# Da triagem, o fluxo pode bifurcar
workflow.add_conditional_edges(
    "triage",          # Nó de origem
    route_step,        # Função que decide
    {                  # Mapa de decisão
        "fetch_data": "fetch_data",
        "generate_answer": "generate_answer"
    }
)

# 6. Adicionando Arestas Normais (Edges)
# Fluxo linear: Buscou dados -> Gera resposta
workflow.add_edge("fetch_data", "generate_answer")

# Fluxo linear: Gerou resposta -> Verifica segurança
workflow.add_edge("generate_answer", "safety_check")

# Fluxo linear: Verificou segurança -> Fim
workflow.add_edge("safety_check", END)

# 7. Compilação
# O .compile() transforma essa definição em um objeto executável (Runnable)
graph = workflow.compile()