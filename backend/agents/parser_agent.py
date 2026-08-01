import os
import json
from typing import Dict
from backend.models.llm_config import get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

def parse_input(raw_input: Dict) -> Dict:
    """
    Cleans, validates, and structures raw doctor input into a standardized JSON format.
    """
    llm = get_llm()
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a senior clinical data analyst. Your job is to take raw, messy medical notes and structure them into a valid JSON object. "
                   "Standardize all fields. Infer risk factors based on history and vitals (e.g., smoker + age 45 = high cardiac risk). "
                   "The output MUST be a JSON object with these exact keys: "
                   "{{age, gender, symptoms_list, vitals, medications, labs, history, family_history, risk_factors}}."),
        ("human", "Raw medical input: {raw_input}"),
    ])
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        structured_data = chain.invoke({"raw_input": json.dumps(raw_input)})
        return structured_data
    except Exception as e:
        print(f"Error in Agent 1 (Parser): {e}")
        # Fallback to a basic structure if LLM fails
        return {
            "age": raw_input.get("age"),
            "gender": raw_input.get("gender"),
            "symptoms_list": raw_input.get("symptoms", "").split(","),
            "vitals": raw_input.get("vitals", {}),
            "medications": raw_input.get("current_medications", ""),
            "labs": raw_input.get("lab_values", ""),
            "history": raw_input.get("patient_history", ""),
            "family_history": raw_input.get("family_history", ""),
            "risk_factors": ["unknown"]
        }

if __name__ == "__main__":
    test_input = {
        "age": 45,
        "gender": "male",
        "symptoms": "chest pain, shortness of breath",
        "vitals": {"BP": "160/100", "HR": 90},
        "current_medications": "none",
        "lab_values": "HbA1c: 6.5",
        "patient_history": "smoker for 20 years",
        "family_history": "father had heart attack at 50"
    }
    print(json.dumps(parse_input(test_input), indent=2))

## 1 st this working 