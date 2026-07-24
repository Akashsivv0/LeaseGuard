from langchain_community.document_loaders import PyPDFLoader
from langchain_chroma import Chroma
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from pydantic import BaseModel
from state import LeaseGuardState
import os

class ClauseAudit(BaseModel):
    severity: str # "SAFE", "MODERATE_RISK", "HIGH_LEGAL_RISK"
    citation: str
    explanation: str

def get_chroma_db():
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    pdf_path = os.path.join("mock_data", "tenant_rights_guide.pdf")
    
    # We will simply load and embed in-memory for this node execution
    # In a real system, we'd persist this db.
    loader = PyPDFLoader(pdf_path)
    docs = loader.load_and_split()
    
    db = Chroma.from_documents(docs, embeddings)
    return db

def rag_auditor_node(state: LeaseGuardState) -> LeaseGuardState:
    print("Running RAG Auditor Node...")
    db = get_chroma_db()
    retriever = db.as_retriever(search_kwargs={"k": 2})
    
    llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
    structured_llm = llm.with_structured_output(ClauseAudit)
    
    parsed_data = state.get("parsed_data", {})
    clauses = parsed_data.get("clauses", [])
    
    flagged = state.get("flagged_clauses", [])
    
    for clause in clauses:
        # Retrieve relevant laws
        docs = retriever.invoke(clause.get("raw_text", ""))
        context = "\n".join([d.page_content for d in docs])
        
        prompt = f"""
        You are a legal auditor. Assess if the following lease clause is legal based on the local housing guidelines provided.
        
        Guidelines:
        {context}
        
        Lease Clause:
        {clause.get("raw_text", "")}
        
        Determine the severity (SAFE, MODERATE_RISK, HIGH_LEGAL_RISK), provide a citation to the guideline, and an explanation.
        """
        
        audit = structured_llm.invoke(prompt)
        
        if audit.severity != "SAFE":
            flagged.append({
                "id": clause.get("id"),
                "title": clause.get("title"),
                "raw_text": clause.get("raw_text"),
                "category": clause.get("category"),
                "severity": audit.severity,
                "citation": audit.citation,
                "explanation": audit.explanation
            })
            
    state["flagged_clauses"] = flagged
    return state
