from langchain_groq import ChatGroq
from state import LeaseGuardState
from pydantic import BaseModel
import json

class RedlineSuggestion(BaseModel):
    id: str
    suggested_text: str
    reasoning: str

class EmailDrafts(BaseModel):
    polite: str
    firm: str
    escrow_warning: str

def redline_node(state: LeaseGuardState) -> LeaseGuardState:
    print("Running Redline Node...")
    flagged = state.get("flagged_clauses", [])
    
    if not flagged:
        state["negotiation_emails"] = {}
        return state

    llm = ChatGroq(model="llama-3.1-8b-instant", temperature=0.2)
    
    # 1. Generate redline suggestions
    structured_redline = llm.with_structured_output(RedlineSuggestion)
    
    redlines = []
    for issue in flagged:
        prompt = f"""
        You are a tenant rights lawyer. The following lease clause was flagged:
        Original Clause: {issue.get('raw_text')}
        Issue: {issue.get('explanation')}
        Citation: {issue.get('citation')}
        
        Write a fair, tenant-friendly alternative clause that complies with the law.
        """
        suggestion = structured_redline.invoke(prompt)
        issue["suggested_text"] = suggestion.suggested_text
        issue["redline_reasoning"] = suggestion.reasoning
    
    # 2. Generate Emails
    structured_emails = llm.with_structured_output(EmailDrafts)
    
    issues_summary = json.dumps([{
        "title": i.get("title"), 
        "issue": i.get("explanation"), 
        "suggestion": i.get("suggested_text")
    } for i in flagged])
    
    email_prompt = f"""
    You are a legal assistant drafting emails for a tenant to send to their landlord regarding unfair lease terms.
    
    Here are the issues and suggested changes:
    {issues_summary}
    
    Write 3 distinct email variations:
    1. polite: Soft & Polite, assuming the landlord made a mistake.
    2. firm: Firm & Legal, citing the laws directly.
    3. escrow_warning: Formal Escrow Threat, warning that rent will be put in escrow if the lease is not amended.
    """
    
    drafts = structured_emails.invoke(email_prompt)
    
    state["negotiation_emails"] = drafts.dict()
    
    return state
