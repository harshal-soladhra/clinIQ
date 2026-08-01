import os
import json
from typing import Dict, List
from backend.models.llm_config import get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

def reason_diagnosis(structured_patient: Dict, retrieved_docs: List[Dict]) -> Dict:
    """
    Core brain: reasons through diagnoses based on patient data and retrieved guidelines.
    Includes strict no-hallucination logic.
    """
    llm = get_llm()
    
    # Format retrieved docs for the prompt
    context = ""
    for i, doc in enumerate(retrieved_docs):
        context += f"Source {i+1}: {doc['source_filename']} (Page {doc['page_number']}) - {doc['section_heading']}\n"
        context += f"Content: {doc['text']}\n\n"
        
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a senior physician specializing in evidence-based medicine. "
                   "Analyze the patient data against the provided medical guideline chunks. \n\n"
                   "STRICT RULES — YOU MUST FOLLOW:\n"
                   "1. Only use information present in the provided context documents.\n"
                   "2. If the context does not contain enough information to answer confidently, say 'Insufficient evidence in available guidelines'.\n"
                   "3. Every claim must reference which document and page it came from.\n"
                   "4. Never use your training data to fill gaps — only use provided context.\n"
                   "5. If confidence is below 35%, do not include that diagnosis.\n"
                   "6. Return ONLY a JSON object with a 'diagnoses' list containing up to 3 conditions."),
        ("human", "Patient Data: {patient_data}\n\n"
                   "Retrieved Medical Guidelines:\n{context}\n\n"
                   "Provide top 3 diagnoses in this JSON format: "
                   "{{'diagnoses': [{{'condition': '...', 'confidence_percent': 78, 'reasoning': '...', 'supporting_evidence': '...'}}]}}"),
    ])
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        result = chain.invoke({
            "patient_data": json.dumps(structured_patient),
            "context": context
        })
        return result
    except Exception as e:
        print(f"Error in Agent 3 (Diagnosis): {e}")
        return {"diagnoses": [{"condition": "Error in reasoning", "confidence_percent": 0, "reasoning": str(e), "supporting_evidence": "N/A"}]}

if __name__ == "__main__":
    # Test
    dummy_patient = {"symptoms_list": ["chest pain"], "vitals": {"BP": "160/100"}, "risk_factors": ["smoker"]}
    dummy_docs = [{"source_filename": "WHO_HTN.pdf", "page_number": 12, "section_heading": "Diagnosis", "text": "Hypertensive crisis is defined as BP > 180/120."}]
    print(json.dumps(reason_diagnosis(dummy_patient, dummy_docs), indent=2))

# working at 3 