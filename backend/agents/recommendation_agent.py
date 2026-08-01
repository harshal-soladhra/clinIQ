import os
import json
from typing import Dict, List
from backend.models.llm_config import get_llm
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

def recommend_next_steps(structured_patient: Dict, diagnoses: List[Dict], risks: Dict, retrieved_docs: List[Dict]) -> Dict:
    """
    Suggests next steps, tests, and referrals based on reasoning and guidelines.
    """
    llm = get_llm()
    
    context = ""
    for i, doc in enumerate(retrieved_docs):
        context += f"Source {i+1}: {doc['source_filename']} (Page {doc['page_number']})\nContent: {doc['text']}\n\n"

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a clinical coordinator. Based on the diagnosis reasoning and risk flags, "
                   "suggest the best next steps for the physician. \n\n"
                   "Instructions:\n"
                   "1. Recommend specific tests to confirm each diagnosis (with reasoning).\n"
                   "2. Assign urgency level (ROUTINE / URGENT / EMERGENCY).\n"
                   "3. Suggest specialist referrals if necessary.\n"
                   "4. Cite sources from provided document context for each recommendation.\n\n"
                   "Return a JSON object with: recommended_tests (list of {{test_name, reason, urgency, source_citation}}), "
                   "specialist_referral (string), follow_up_timeline (string), summary (paragraph)."),
        ("human", "Patient: {patient}\nDiagnoses: {diagnoses}\nRisks: {risks}\nContext: {context}"),
    ])
    
    chain = prompt | llm | JsonOutputParser()
    
    try:
        result = chain.invoke({
            "patient": json.dumps(structured_patient),
            "diagnoses": json.dumps(diagnoses),
            "risks": json.dumps(risks),
            "context": context
        })
        return result
    except Exception as e:
        print(f"Error in Agent 5 (Recommendations): {e}")
        return {
            "recommended_tests": [],
            "specialist_referral": "N/A",
            "follow_up_timeline": "N/A",
            "summary": "Error generating recommendations."
        }

if __name__ == "__main__":
    # Test
    dummy_patient = {"age": 45}
    dummy_diagnoses = [{"condition": "Chest Pain"}]
    dummy_risks = {"risk_level": "HIGH"}
    dummy_docs = [{"source_filename": "NIH_ACS.pdf", "page_number": 5, "text": "ECG is the first-line test."}]
    print(json.dumps(recommend_next_steps(dummy_patient, dummy_diagnoses, dummy_risks, dummy_docs), indent=2))


# working at 5