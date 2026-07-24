from pydantic import BaseModel, Field
from typing import List
from pypdf import PdfReader
from langchain_groq import ChatGroq
from state import LeaseGuardState

class Clause(BaseModel):
    id: str
    title: str
    raw_text: str
    category: str # "Rent", "Deposit", "Maintenance", "Termination"

class ParsedLease(BaseModel):
    monthly_rent: float
    security_deposit: float
    notice_period_days: int
    clauses: List[Clause]

def extract_node(state: LeaseGuardState) -> LeaseGuardState:
    print("Running Extractor Node...")
    pdf_path = state["pdf_path"]
    
    # Read PDF
    reader = PdfReader(pdf_path)
    raw_text = ""
    for page in reader.pages:
        text = page.extract_text()
        if text:
            raw_text += text + "\n"
            
    state["raw_text"] = raw_text

    # LLM extraction
    llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0)
    structured_llm = llm.with_structured_output(ParsedLease)
    
    prompt = f"""
    You are an expert legal assistant. Extract the requested fields from the following lease agreement text.
    If you cannot find an exact number for a field, try to infer it from context, or use 0 if not present.
    For clauses, group the main points into distinct Clause objects with categories like Rent, Deposit, Maintenance, and Termination.
    
    Lease Text:
    {raw_text}
    """
    
    result = structured_llm.invoke(prompt)
    
    state["parsed_data"] = result.dict()
    return state
