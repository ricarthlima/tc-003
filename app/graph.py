# app/graph.py
from langgraph.graph import StateGraph, END
from app.state import MedicalState
from app.nodes import triage_node, fetch_data_node, generate_answer_node, safety_check_node

def route_decision(state: MedicalState):
    if state.get('patient_id'):
        return "fetch_data"
    return "generate_answer"

workflow = StateGraph(MedicalState)

workflow.add_node("triage", triage_node)
workflow.add_node("fetch_data", fetch_data_node)
workflow.add_node("generate_answer", generate_answer_node)
workflow.add_node("safety_check", safety_check_node)

workflow.set_entry_point("triage")

workflow.add_conditional_edges(
    "triage",
    route_decision,
    {"fetch_data": "fetch_data", "generate_answer": "generate_answer"}
)

workflow.add_edge("fetch_data", "generate_answer")
workflow.add_edge("generate_answer", "safety_check")
workflow.add_edge("safety_check", END)

graph = workflow.compile()