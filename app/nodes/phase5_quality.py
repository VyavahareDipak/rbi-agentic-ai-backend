import time
import asyncio
from typing import Dict, Any
from app.graph.state import RBIState

async def validator_node(state: RBIState) -> Dict[str, Any]:
    """
    Phase 5: Validation Gate.
    Runs rule checks (10ms) to ensure data is clean, formatted, and safe to show.
    """
    start_time = time.time()
    
    # Grab results from whatever tool executed in Phase 4
    sql_res = state.get("sql_result", {})
    nosql_res = state.get("nosql_result", {})
    vector_res = state.get("vector_result", {})
    joined_res = state.get("joined_result", {})
    
    # --- Mocked Rule Checks (10ms) ---
    await asyncio.sleep(0.01) 
    
    # Example Failure Condition: If SQL was supposed to run but returned nothing
    if "sql" in state.get("sources", []) and not sql_res.get("rows"):
        # We will flag this as a fail, which the router can use to escalate to Vector search
        latency = round((time.time() - start_time) * 1000, 2)
        return {
            "validation_status": "FAIL",
            "invalid_reason": "SQL query returned 0 rows.",
            "confidence": 0.0,
            "audit_log": [{"node": "validator", "status": "FAIL", "latency_ms": latency}]
        }

    # If data looks good
    latency = round((time.time() - start_time) * 1000, 2)
    return {
        "validation_status": "PASS",
        "confidence": 0.95,
        "audit_log": [{"node": "validator", "status": "PASS", "latency_ms": latency}]
    }