from typing import List, Dict
from backend.models.llm_config import get_llm
from backend.rag.retriever import retrieve

def chat(user_message: str, conversation_history: list) -> dict:
    """
    Stateless medical chatbot agent.
    """
    llm = get_llm()
    
    # 1. Retrieve top 5 relevant chunks from ChromaDB using user_message
    context_chunks = retrieve(user_message, top_k=5)
    context_text = "\n\n".join([f"Source: {c['source_filename']} (Page {c['page_number']})\nContent: {c['text']}" for c in context_chunks])
    
    # 2. Build prompt
    system_instruction = (
        "You are ClinIQ Assistant, a medical information chatbot.\n"
        "STRICT RULES:\n"
        "1. Only answer health, medicine, disease, symptom, medication questions\n"
        "2. Only use the provided document context — never your training data\n"
        "3. Never diagnose individuals or give personal medical advice\n"
        "4. Always end with: Consult a qualified doctor for personal advice.\n"
        "5. Always cite source document name in your answer\n"
        "6. If question is non-medical reply exactly: I only answer medical questions."
    )
    
    # Implementation of medical check (basic heuristic or LLM based)
    # The requirement says "If is_medical false -> show response in orange color" 
    # and "If question is non-medical reply exactly: I only answer medical questions."
    
    full_history = conversation_history[-10:] if conversation_history else []
    
    messages = [
        {"role": "system", "content": system_instruction},
    ]
    
    # Add history
    for msg in full_history:
        messages.append(msg)
        
    # Add context and user message
    prompt = f"Context from medical guidelines:\n{context_text}\n\nUser Question: {user_message}"
    messages.append({"role": "user", "content": prompt})
    
    response = llm.invoke(messages)
    answer = response.content
    
    is_medical = True
    if "I only answer medical questions" in answer:
        is_medical = False
        
    # Extract sources
    sources = []
    seen_sources = set()
    for chunk in context_chunks:
        source_name = chunk['source_filename']
        if source_name not in seen_sources:
            sources.append({"document": source_name, "page": chunk['page_number']})
            seen_sources.add(source_name)
            
    return {
        "answer": answer,
        "sources": sources,
        "is_medical": is_medical
    }
