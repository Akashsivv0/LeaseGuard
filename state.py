from typing import TypedDict, List, Dict, Any

class LeaseGuardState(TypedDict):
    pdf_path: str
    raw_text: str
    parsed_data: Dict[str, Any]
    financial_risk_score: float
    flagged_clauses: List[Dict[str, Any]]
    negotiation_emails: Dict[str, str]
    audit_report_path: str
    approved_by_human: bool
