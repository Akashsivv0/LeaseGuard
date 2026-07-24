import os
import shutil
from fastapi import FastAPI, UploadFile, File, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates
from main import build_graph

app = FastAPI(title="LeaseGuard API")

# Ensure directories exist
os.makedirs("templates", exist_ok=True)
os.makedirs("uploads", exist_ok=True)
os.makedirs("mock_data", exist_ok=True)

templates = Jinja2Templates(directory="templates")

# We build the graph once (but we won't use interrupt_before for the API to allow synchronous execution)
# To avoid the interrupt, we can just compile it without checkpointer or interrupt_before for the API
from langgraph.graph import StateGraph, START, END
from state import LeaseGuardState
from nodes.extractor import extract_node
from nodes.finance import finance_node
from nodes.rag_auditor import rag_auditor_node
from nodes.redline import redline_node

def build_api_graph():
    builder = StateGraph(LeaseGuardState)
    builder.add_node("extractor", extract_node)
    builder.add_node("finance", finance_node)
    builder.add_node("rag_auditor", rag_auditor_node)
    builder.add_node("redline", redline_node)
    # We skip pdf_generator because we are returning JSON to the UI
    
    builder.add_edge(START, "extractor")
    builder.add_edge("extractor", "finance")
    builder.add_edge("finance", "rag_auditor")
    builder.add_edge("rag_auditor", "redline")
    builder.add_edge("redline", END)
    
    return builder.compile()

api_graph = build_api_graph()

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.post("/api/audit")
async def audit_lease(file: UploadFile = File(...)):
    if not os.environ.get("GROQ_API_KEY"):
        return JSONResponse(status_code=500, content={"error": "GROQ_API_KEY environment variable not set on the server."})
        
    file_path = f"uploads/{file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    # Make sure we have mock_data/tenant_rights_guide.pdf for RAG
    if not os.path.exists("mock_data/tenant_rights_guide.pdf"):
        # Just in case, generate it if missing
        from generate_mocks import create_tenant_rights
        create_tenant_rights()
        
    initial_state = {"pdf_path": file_path}
    
    try:
        config = {"configurable": {"thread_id": "api_1"}}
        state = None
        for event in api_graph.stream(initial_state, config=config, stream_mode="values"):
            state = event
            
        return JSONResponse(content={
            "financial_risk_score": state.get("financial_risk_score", 0),
            "parsed_data": state.get("parsed_data", {}),
            "flagged_clauses": state.get("flagged_clauses", []),
            "negotiation_emails": state.get("negotiation_emails", {})
        })
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})
