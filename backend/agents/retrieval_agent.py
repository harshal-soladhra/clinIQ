from typing import List, Dict
from backend.rag.retriever import retrieve

def retrieve_guidelines(structured_patient: Dict) -> List[Dict]:
    """
    Builds a smart search query from structured patient data and retrieves relevant guideline chunks.
    """
    symptoms = ", ".join(structured_patient.get("symptoms_list", []))
    vitals = str(structured_patient.get("vitals", {}))
    risk_factors = ", ".join(structured_patient.get("risk_factors", []))
    
    # Construct a comprehensive query
    search_query = f"{symptoms} {vitals} {risk_factors} diagnosis clinical guidelines management treatment"
    
    print(f"Agent 2 searching for: {search_query}")
    
    retrieved_docs = retrieve(search_query, top_k=6)
    
    return retrieved_docs

if __name__ == "__main__":
    # Test
    dummy_patient = {
        "symptoms_list": ["chest pain", "shortness of breath"],
        "vitals": {"BP": "160/100"},
        "risk_factors": ["smoker", "high cardiac risk"]
    }
    docs = retrieve_guidelines(dummy_patient)
    for doc in docs:
        print(f"\n--- {doc['source_filename']} ---")
        print(doc['text'][:200])

# this is the work at the second 2 