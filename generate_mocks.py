import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

def create_unfair_lease():
    os.makedirs('mock_data', exist_ok=True)
    c = canvas.Canvas('mock_data/sample_unfair_lease.pdf', pagesize=letter)
    text = c.beginText(40, 750)
    text.setFont("Helvetica", 12)
    lines = [
        "RESIDENTIAL LEASE AGREEMENT",
        "-----------------------------",
        "1. Rent: The Tenant agrees to pay a monthly rent of $1,500.",
        "",
        "2. Security Deposit: The Tenant shall pay a security deposit of $5,000 before move-in.",
        "",
        "3. Notice Period: The Tenant must provide at least 60 days' written notice",
        "   prior to terminating the lease. A failure to do so will result in a penalty fee.",
        "",
        "4. Maintenance: The Tenant is responsible for a mandatory monthly",
        "   maintenance charge of $200, which is subject to change at the Landlord's discretion.",
        "",
        "5. Late Fees: A late fee of $150 will be charged for any rent payment received after the 3rd of the month."
    ]
    for line in lines:
        text.textLine(line)
    c.drawText(text)
    c.save()
    print("Created mock_data/sample_unfair_lease.pdf")

def create_tenant_rights():
    os.makedirs('mock_data', exist_ok=True)
    c = canvas.Canvas('mock_data/tenant_rights_guide.pdf', pagesize=letter)
    text = c.beginText(40, 750)
    text.setFont("Helvetica", 12)
    lines = [
        "TENANT RIGHTS & RENT CONTROL ACT (LOCAL GUIDELINES)",
        "---------------------------------------------------",
        "Section 1: Security Deposits",
        "- The maximum allowable security deposit is legally capped at one (1) month's rent.",
        "- Any deposit collected exceeding this amount is unlawful.",
        "",
        "Section 2: Lease Termination & Notice Periods",
        "- The standard notice period for lease termination is 30 days.",
        "- Clauses enforcing longer notice periods (e.g., 60 days) are unenforceable",
        "  unless explicitly agreed upon with reciprocal concessions.",
        "",
        "Section 3: Maintenance & Hidden Fees",
        "- Landlords may not arbitrarily increase maintenance charges without 90 days' notice.",
        "- Unjustified maintenance or utility charges that were not clearly stipulated",
        "  as fixed amounts in the initial lease are prohibited.",
        "",
        "Section 4: Late Penalties",
        "- Late fees must be reasonable and shall not exceed 5% of the monthly rent."
    ]
    for line in lines:
        text.textLine(line)
    c.drawText(text)
    c.save()
    print("Created mock_data/tenant_rights_guide.pdf")

if __name__ == "__main__":
    create_unfair_lease()
    create_tenant_rights()
