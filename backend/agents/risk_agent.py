import os
import json
from typing import Dict, List
from backend.models.llm_config import get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

def flag_risks(structured_patient: Dict, diagnoses: List[Dict]) -> Dict:
    """
    Analyzes potential drug interactions, emergency red flags, and contraindications.
    """
    llm = get_llm()
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an emergency medicine specialist and clinical pharmacologist. "
                   "Evaluate the patient data and potential diagnoses for immediate risks. \n\n"
                   "Analyze:\n"
                   "1. Current medications for dangerous interactions.\n"
                   "2. Vital signs for emergency red flags (e.g. BP > 180 = hypertensive emergency).\n"
                   "3. Combination of diagnosis + medications for contraindications.\n"
                   "4. Age/gender specific risk factors.\n\n"
                   "Return a JSON object with: red_flags (list), drug_interactions (list), risk_level (LOW/MEDIUM/HIGH/CRITICAL), immediate_action_required (boolean)."),
        ("human", "Patient Data: {patient_data}\nDiagnoses: {diagnoses}"),
    ])
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        result = chain.invoke({
            "patient_data": json.dumps(structured_patient),
            "diagnoses": json.dumps(diagnoses)
        })
        return result
    except Exception as e:
        print(f"Error in Agent 4 (Risk): {e}")
        return {
            "red_flags": ["Error in risk assessment"],
            "drug_interactions": [],
            "risk_level": "UNKNOWN",
            "immediate_action_required": False
        }

if __name__ == "__main__":
    # Test
    dummy_patient = {"vitals": {"BP": "190/110"}, "medications": "NSAIDs"}
    dummy_diagnoses = [{"condition": "Hypertensive Crisis"}]
    print(json.dumps(flag_risks(dummy_patient, dummy_diagnoses), indent=2))

# working at 4