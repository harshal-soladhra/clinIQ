import os
from typing import List, Dict
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from rank_bm25 import BM25Okapi
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env")))

class HybridRetriever:
    def __init__(self):
        self.persist_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "chromadb_data"))
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.collection_name = "medical_guidelines"
        
        # Initialize vector store
        if os.path.exists(self.persist_dir):
            self.vector_store = Chroma(
                persist_directory=self.persist_dir,
                embedding_function=self.embeddings,
                collection_name=self.collection_name
            )
        else:
            self.vector_store = None
            print("Warning: ChromaDB collection not found. Run ingest.py first.")

        self.bm25 = None
        self.all_docs = []
        self._initialize_bm25()

    def _initialize_bm25(self):
        """Initializes BM25 with all documents in the collection."""
        if self.vector_store:
            # Get all documents from ChromaDB
            results = self.vector_store.get()
            if results and 'documents' in results:
                self.all_docs = [
                    {
                        "text": text,
                        "metadata": meta
                    }
                    for text, meta in zip(results['documents'], results['metadatas'])
                ]
                
                # Tokenize for BM25
                tokenized_corpus = [doc["text"].lower().split() for doc in self.all_docs]
                if tokenized_corpus:
                    self.bm25 = BM25Okapi(tokenized_corpus)

    def retrieve(self, query: str, top_k: int = 6) -> List[Dict]:
        """
        Combines Semantic (ChromaDB) and Keyword (BM25) search.
        """
        if not self.vector_store or not self.bm25:
            return []

        # 1. Semantic Search (top 10)
        semantic_results = self.vector_store.similarity_search_with_relevance_scores(query, k=10)
        
        # 2. BM25 Keyword Search (top 10)
        tokenized_query = query.lower().split()
        bm25_scores = self.bm25.get_scores(tokenized_query)
        
        # Get indices of top 10 BM25 scores
        top_n_indices = sorted(range(len(bm25_scores)), key=lambda i: bm25_scores[i], reverse=True)[:10]
        bm25_results = [self.all_docs[i] for i in top_n_indices]

        # 3. Combine and Re-rank (Simplified Reciprocal Rank Fusion / deduplication)
        combined_results = {}
        
        # Add semantic results
        for doc, score in semantic_results:
            doc_id = f"{doc.metadata.get('source')}_{doc.metadata.get('chunk_index')}"
            combined_results[doc_id] = {
                "text": doc.page_content,
                "source_filename": doc.metadata.get("source"),
                "page_number": doc.metadata.get("page_number"),
                "section_heading": doc.metadata.get("section_heading"),
                "score": score
            }

        # Add BM25 results (if not already present, or potentially boost? 
        # For simplicity, we just ensure variety and unique chunks)
        for doc in bm25_results:
            doc_id = f"{doc['metadata'].get('source')}_{doc['metadata'].get('chunk_index')}"
            if doc_id not in combined_results:
                combined_results[doc_id] = {
                    "text": doc["text"],
                    "source_filename": doc["metadata"].get("source"),
                    "page_number": doc["metadata"].get("page_number"),
                    "section_heading": doc["metadata"].get("section_heading"),
                    "score": 0.5 # Default score for keyword-only matches
                }

        # Sort combined results by score and take top_k
        final_results = sorted(combined_results.values(), key=lambda x: x['score'], reverse=True)[:top_k]
        return final_results

# Convenience function for agents
def retrieve(query: str, top_k: int = 6) -> List[Dict]:
    retriever = HybridRetriever()
    return retriever.retrieve(query, top_k)

if __name__ == "__main__":
    # Test query
    sample_query = "chest pain hypertension treatment"
    results = retrieve(sample_query)
    for res in results:
        print(f"Source: {res['source_filename']} (Page {res['page_number']}) - {res['section_heading']}")
        print(f"Content snippet: {res['text'][:100]}...\n")
