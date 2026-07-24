from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from state import LeaseGuardState

def pdf_generator_node(state: LeaseGuardState) -> LeaseGuardState:
    print("Running PDF Generator Node...")
    output_path = "LeaseGuard_Audit_Report.pdf"
    
    c = canvas.Canvas(output_path, pagesize=letter)
    text = c.beginText(40, 750)
    text.setFont("Helvetica", 10)
    
    lines = [
        "LEASEGUARD AUDIT REPORT",
        "=======================",
        "",
        f"Financial Risk Score: {state.get('financial_risk_score', 0)}",
        "",
        "FLAGGED CLAUSES:",
        "----------------"
    ]
    
    flagged = state.get("flagged_clauses", [])
    for issue in flagged:
        lines.append(f"Issue: {issue.get('title')}")
        lines.append(f"Severity: {issue.get('severity')}")
        lines.append(f"Explanation: {issue.get('explanation')}")
        lines.append(f"Citation: {issue.get('citation')}")
        if issue.get("suggested_text"):
            lines.append(f"Suggested Redline: {issue.get('suggested_text')}")
        lines.append("")
        
    lines.append("NEGOTIATION EMAIL DRAFT (Selected by Human):")
    lines.append("------------------------------------------")
    
    emails = state.get("negotiation_emails", {})
    # For now, we just print out all of them, or if a human selected one, we print that.
    # main.py handles selection. We assume state["selected_email"] exists if approved.
    selected = state.get("selected_email_type", "polite")
    draft = emails.get(selected, "No draft available.")
    
    # Simple line wrapping
    import textwrap
    wrapped_draft = textwrap.wrap(draft, width=80)
    lines.extend(wrapped_draft)
    
    for line in lines:
        text.textLine(line)
        # Handle page breaks
        if text.getY() < 40:
            c.drawText(text)
            c.showPage()
            text = c.beginText(40, 750)
            text.setFont("Helvetica", 10)
            
    c.drawText(text)
    c.save()
    
    state["audit_report_path"] = output_path
    print(f"Generated Audit Report at: {output_path}")
    return state
