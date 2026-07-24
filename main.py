import os
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver
from state import LeaseGuardState
from nodes.extractor import extract_node
from nodes.finance import finance_node
from nodes.rag_auditor import rag_auditor_node
from nodes.redline import redline_node
from nodes.pdf_generator import pdf_generator_node
import warnings
warnings.filterwarnings("ignore")

def build_graph():
    builder = StateGraph(LeaseGuardState)
    builder.add_node("extractor", extract_node)
    builder.add_node("finance", finance_node)
    builder.add_node("rag_auditor", rag_auditor_node)
    builder.add_node("redline", redline_node)
    builder.add_node("pdf_generator", pdf_generator_node)
    
    builder.add_edge(START, "extractor")
    builder.add_edge("extractor", "finance")
    builder.add_edge("finance", "rag_auditor")
    builder.add_edge("rag_auditor", "redline")
    builder.add_edge("redline", "pdf_generator")
    builder.add_edge("pdf_generator", END)
    
    checkpointer = MemorySaver()
    graph = builder.compile(checkpointer=checkpointer, interrupt_before=["pdf_generator"])
    return graph

if __name__ == "__main__":
    if "GEMINI_API_KEY" not in os.environ:
        print("Error: GEMINI_API_KEY environment variable not set.")
        exit(1)
        
    graph = build_graph()
    
    config = {"configurable": {"thread_id": "1"}}
    initial_state = {"pdf_path": "mock_data/sample_unfair_lease.pdf"}
    
    print("Starting LeaseGuard Pipeline...")
    for event in graph.stream(initial_state, config=config, stream_mode="values"):
        pass
        
    state = graph.get_state(config).values
    
    print("\n--- HUMAN IN THE LOOP ---")
    emails = state.get("negotiation_emails", {})
    print("Available Email Drafts:")
    for key, draft in emails.items():
        print(f"\n[{key.upper()}]\n{draft}\n")
        
    choice = input("Which email draft would you like to include in the report? (polite/firm/escrow_warning): ").strip().lower()
    if choice not in ["polite", "firm", "escrow_warning"]:
        print("Invalid choice, defaulting to 'polite'")
        choice = "polite"
        
    print(f"Selected: {choice}")
    
    # Update state and resume
    graph.update_state(config, {"selected_email_type": choice})
    for event in graph.stream(None, config=config, stream_mode="values"):
        pass
        
    print("Pipeline finished successfully.")
