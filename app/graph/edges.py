from typing import Literal
from app.graph.state import RBIState

def route_l1(state: RBIState) -> Literal["decompose_and_paraphrase", "error_handler"]:
    if state.get("is_valid"):
        return "decompose_and_paraphrase"
    return "error_handler"

def route_sources(state: RBIState) -> Literal["nl_sql_tool", "nl_nosql_tool", "vector_search_tool", "parallel_executor"]:
    """
    Conditional Edge: Evaluates state.sources and routes to the correct Phase 4 execution tool.
    Multi-source queries are sent to the parallel execution block.
    """
    # If it was a cache hit early on, we bypass tool execution
    if state.get("query_type") == "cache_hit":
        return "vector_search_tool" # Dummy passthrough for now, will intercept in later graph logic

    sources = state.get("sources", [])
    
    # If multiple sources, trigger asyncio.gather tool wrapper
    if len(sources) > 1:
        return "parallel_executor"
        
    # Otherwise, execute single dedicated source
    if sources == ["sql"]:
        return "nl_sql_tool"
    if sources == ["nosql"]:
        return "nl_nosql_tool"
    if sources == ["vector"]:
        return "vector_search_tool"
        
    # Safe fallback if empty or invalid
    return "vector_search_tool"

# Add this to the bottom of app/graph/edges.py

def route_validator(state: RBIState) -> Literal["viz_tool", "vector_search_tool", "error_handler"]:
    """
    Conditional Edge: Checks validation status.
    If PASS/LOW_CONF -> Proceed to Viz & Synthesis
    If FAIL due to empty SQL -> Escalate to Vector Search (Auto-healing)
    If FAIL entirely -> Error Handler
    """
    status = state.get("validation_status")
    sql_res = state.get("sql_result")
    sources = state.get("sources", [])
    
    # Auto-escalation logic: If SQL failed to find rows, but we are allowed to check documents
    if status == "FAIL" and (sql_res is None or not sql_res.get("rows")) and "vector" in sources:
        return "vector_search_tool"
        
    if status in ["PASS", "LOW_CONF"]:
        return "viz_tool"
        
    return "error_handler"