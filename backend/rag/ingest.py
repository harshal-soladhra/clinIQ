import os
import fitz  # PyMuPDF
import re
from typing import List, Dict
from langchain_core.documents import Document
from langchain_community.vectorstores import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from dotenv import load_dotenv

# Load environment variables
load_dotenv(dotenv_path=os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".env")))

def extract_text_from_pdf(pdf_path: str) -> List[Dict]:
    """Extracts text from each page of a PDF."""
    doc = fitz.open(pdf_path)
    pages = []
    for page_num in range(len(doc)):
        page = doc.load_page(page_num)
        text = page.get_text("text")
        pages.append({"page_number": page_num + 1, "text": text})
    doc.close()
    return pages

def smart_chunking(text_pages: List[Dict], filename: str) -> List[Document]:
    """
    Chunks text by section headings and paragraphs.
    Ensures chunks have context and stay within token/word limits.
    """
    chunks = []
    current_section = "Initial Summary"
    
    # Simple regex to find potential section headings (e.g., "1. Introduction", "Section A", "CHAPTER")
    section_patterns = [
        r'^\s*(\d+\.?\d*)\s+([A-Z][a-z]+.*)', # numbered sections
        r'^\s*(CHAPTER|Section|SECTION|Chapter)\s+\d+', # chapter labels
        r'^\s*([A-Z]{3,}.*)' # All caps headings
    ]
    
    full_text = ""
    page_map = []
    
    for page in text_pages:
        full_text += page["text"] + "\n"
        # Track start position for each page to map back during chunking
        page_map.append({"start": len(full_text) - len(page["text"]) - 1, "page": page["page_number"]})
        
    # Split by lines to identify headings
    lines = full_text.split('\n')
    current_chunk_text = ""
    chunk_index = 0
    
    for line in lines:
        is_heading = any(re.match(pattern, line) for pattern in section_patterns)
        
        # If we find a heading and the current chunk is large enough, or if it's too large
        if (is_heading and len(current_chunk_text.split()) > 200) or len(current_chunk_text.split()) > 400:
            if current_chunk_text.strip():
                # Determine page number for the start of the chunk
                chunk_page_num = 1
                for pm in reversed(page_map):
                    # This is an approximation for mapping back to page number
                    if full_text.find(current_chunk_text[:50]) >= pm["start"]:
                        chunk_page_num = pm["page"]
                        break
                        
                chunks.append(Document(
                    page_content=f"{current_section}\n\n{current_chunk_text.strip()}",
                    metadata={
                        "source": filename,
                        "section_heading": current_section,
                        "page_number": chunk_page_num,
                        "chunk_index": chunk_index
                    }
                ))
                chunk_index += 1
                current_chunk_text = ""
                if is_heading:
                    current_section = line.strip()
            elif is_heading:
                current_section = line.strip()
        
        current_chunk_text += line + "\n"
        
    # Add final chunk
    if current_chunk_text.strip():
        chunks.append(Document(
            page_content=f"{current_section}\n\n{current_chunk_text.strip()}",
            metadata={
                "source": filename,
                "section_heading": current_section,
                "page_number": text_pages[-1]["page_number"],
                "chunk_index": chunk_index
            }
        ))
        
    return chunks

def main():
    pdf_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data", "medical_pdfs"))
    persist_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "chromadb_data"))
    
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    all_chunks = []
    print(f"Starting ingestion from: {pdf_dir}")
    
    if not os.path.exists(pdf_dir):
        print(f"Error: Directory {pdf_dir} does not exist.")
        return

    for filename in os.listdir(pdf_dir):
        if filename.endswith(".pdf"):
            print(f"Processing {filename}...")
            pdf_path = os.path.join(pdf_dir, filename)
            text_pages = extract_text_from_pdf(pdf_path)
            chunks = smart_chunking(text_pages, filename)
            all_chunks.extend(chunks)
            print(f"Added {len(chunks)} chunks from {filename}")

    if all_chunks:
        print(f"Creating vector database in {persist_dir}...")
        vector_store = Chroma.from_documents(
            documents=all_chunks,
            embedding=embeddings,
            persist_directory=persist_dir,
            collection_name="medical_guidelines"
        )
        print("Ingestion complete.")
    else:
        print("No documents found to ingest.")

if __name__ == "__main__":
    main()
