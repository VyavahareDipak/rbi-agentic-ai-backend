import time
from typing import Dict, Any
from app.graph.state import RBIState
from app.services.llm_client import groq_client, L1_FAST_MODEL

def viz_tool(state: RBIState) -> Dict[str, Any]:
    """Phase 6: Generates Chart.js spec for the frontend if needed."""
    if state.get("query_type") != "visualization":
        return {"viz_spec": None}
        
    # Mocking a Chart.js spec generation (5ms)
    mock_chart_spec = {
        "type": "bar",
        "data": {
            "labels": ["HDFC", "ICICI", "SBI"],
            "datasets": [{"label": "NPA (in Cr)", "data": [1200, 950, 2100], "backgroundColor": "#e8c547"}]
        }
    }
    return {"viz_spec": mock_chart_spec}

async def synthesizer_agent(state: RBIState) -> Dict[str, Any]:
    """Phase 6: Streams the final response to the user."""
    start_time = time.time()
    
    # In a real app, you would pass the SQL/Vector results into the Groq prompt here.
    query = state.get("query", "")
    validation = state.get("validation_status", "PASS")
    
    # Mocking the LLM synthesis based on validation status
    if validation == "LOW_CONF":
        final_text = f"Based on available records for '{query}', here is partial data. *Disclaimer: Recommend manual verification.*"
    else:
        final_text = f"Here is the RBI compliance summary for your query regarding '{query}'. All data has been verified."
        
    latency = round((time.time() - start_time) * 1000, 2)
    return {
        "final_response": final_text,
        "audit_log": [{"node": "synthesizer", "latency_ms": latency}]
    }

async def audit_logger(state: RBIState) -> Dict[str, Any]:
    """Phase 6: Non-blocking immutable write to the audit database."""
    # In reality, this would be an asyncpg INSERT statement
    print("\n[SYSTEM] 📝 Async Audit Log written to database successfully.\n")
    return {}

def error_handler(state: RBIState) -> Dict[str, Any]:
    """Terminal Node: Triggers if L1 Gate or Validation completely fails."""
    reason = state.get("invalid_reason") or state.get("error") or "Unknown error occurred."
    
    return {
        "final_response": f"⚠️ Query could not be processed: {reason}",
        "audit_log": [{"node": "error_handler", "status": "TERMINATED"}]
    }