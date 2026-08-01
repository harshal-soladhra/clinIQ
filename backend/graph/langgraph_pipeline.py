import os
from typing import Dict, TypedDict, List
from langgraph.graph import StateGraph, END
from backend.agents.parser_agent import parse_input
from backend.agents.retrieval_agent import retrieve_guidelines
from backend.agents.diagnosis_agent import reason_diagnosis
from backend.agents.risk_agent import flag_risks
from backend.agents.recommendation_agent import recommend_next_steps

# Define the state schema
class AgentState(TypedDict):
    raw_input: Dict
    structured_patient: Dict
    retrieved_docs: List[Dict]
    diagnoses: List[Dict]
    risks: Dict
    recommendations: Dict
    error: str

def parser_node(state: AgentState):
    print("--- [Agent 1] Parsing Input ---")
    structured = parse_input(state["raw_input"])
    return {"structured_patient": structured}

def retrieval_node(state: AgentState):
    print("--- [Agent 2] Retrieving Guidelines ---")
    docs = retrieve_guidelines(state["structured_patient"])
    return {"retrieved_docs": docs}

def diagnosis_node(state: AgentState):
    print("--- [Agent 3] Reasoning Diagnosis ---")
    result = reason_diagnosis(state["structured_patient"], state["retrieved_docs"])
    
    # Check for confidence gate (Fix 5)
    diagnoses = result.get("diagnoses", [])
    max_confidence = max([d.get("confidence_percent", 0) for d in diagnoses]) if diagnoses else 0
    
    if max_confidence < 35:
        return {
            "diagnoses": diagnoses,
            "error": "Insufficient medical context available for this case. Please consult a specialist directly."
        }
    
    return {"diagnoses": diagnoses}

def risk_node(state: AgentState):
    # Only run if no error
    if state.get("error"):
        return {}
    print("--- [Agent 4] Flagging Risks ---")
    risks = flag_risks(state["structured_patient"], state["diagnoses"])
    return {"risks": risks}

def recommendation_node(state: AgentState):
    # Only run if no error
    if state.get("error"):
        return {}
    print("--- [Agent 5] Recommending Next Steps ---")
    recs = recommend_next_steps(
        state["structured_patient"], 
        state["diagnoses"], 
        state["risks"], 
        state["retrieved_docs"]
    )
    return {"recommendations": recs}

# Build the graph
workflow = StateGraph(AgentState)

# Add nodes
workflow.add_node("parser", parser_node)
workflow.add_node("retriever", retrieval_node)
workflow.add_node("diagnosis", diagnosis_node)
workflow.add_node("risk_flagger", risk_node)
workflow.add_node("recommender", recommendation_node)

# Define edges
workflow.set_entry_point("parser")
workflow.add_edge("parser", "retriever")
workflow.add_edge("retriever", "diagnosis")

# Conditional path based on confidence gate
def check_confidence(state: AgentState):
    if state.get("error"):
        return "end"
    return "continue"

workflow.add_conditional_edges(
    "diagnosis",
    check_confidence,
    {
        "continue": "risk_flagger",
        "end": END
    }
)

workflow.add_edge("risk_flagger", "recommender")
workflow.add_edge("recommender", END)

# Compile the graph
cliniq_pipeline = workflow.compile()

def run_pipeline(raw_input: Dict) -> Dict:
    """Runs the full pipeline and returns the result."""
    initial_state = {
        "raw_input": raw_input,
        "structured_patient": {},
        "retrieved_docs": [],
        "diagnoses": [],
        "risks": {},
        "recommendations": {},
        "error": ""
    }
    
    result = cliniq_pipeline.invoke(initial_state)
    return result

if __name__ == "__main__":
    test_input = {
        "age": 45,
        "gender": "male",
        "symptoms": "chest pain",
        "vitals": {"BP": "160/100"}
    }
    final_output = run_pipeline(test_input)
    print("\n--- FINAL PIPELINE OUTPUT ---")
    print(final_output)

# working at 6