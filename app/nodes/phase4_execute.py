import asyncio
import time
from typing import Dict, Any
from app.graph.state import RBIState
from app.utils.guardrails import validate_sql_query, validate_nosql_query
from app.services.llm_client import groq_client, L1_FAST_MODEL

# ==========================================
# INDIVIDUAL TOOL NODES
# ==========================================
async def nl_sql_tool(state: RBIState) -> Dict[str, Any]:
    """Phase 4: Natural Language to SQL."""
    start_time = time.time()
    
    # 1. & 2. Fetch schema & rules (Simulated 0ms)
    # 3. LLM Generates SQL (Simulated for hackathon speed without full DB)
    generated_sql = f"SELECT * FROM banking_data LIMIT 500;" 
    
    # 4. AST Guard Rail (2ms)
    if not validate_sql_query(generated_sql):
        return {"error": "SQL Guardrail Blocked Query", "audit_log": [{"tool": "nl_sql", "status": "BLOCKED"}]}
    
    # 5. Execute via asyncpg (Simulated 50ms)
    await asyncio.sleep(0.05)
    mock_rows = [{"bank_id": "HDFC01", "npa_val": 1500000}]
    
    latency = round((time.time() - start_time) * 1000, 2)
    return {
        "sql_result": {"rows": mock_rows, "metadata": {"query_hash": "xyz123"}},
        "audit_log": [{"tool": "nl_sql", "row_count": len(mock_rows), "latency_ms": latency}]
    }

async def nl_nosql_tool(state: RBIState) -> Dict[str, Any]:
    """Phase 4: Natural Language to MongoDB."""
    start_time = time.time()
    
    # LLM generates Mongo Query (Simulated)
    generated_mongo = 'db.complaints.find({"type": "fraud"}).limit(200)'
    
    # Guard Rails
    if not validate_nosql_query(generated_mongo):
        return {"error": "NoSQL Guardrail Blocked Query", "audit_log": [{"tool": "nl_nosql", "status": "BLOCKED"}]}
        
    # Execute via Motor (Simulated 50ms)
    await asyncio.sleep(0.05)
    mock_docs = [{"bank_id": "ICICI02", "complaint": "UPI Fraud", "status": "open"}]
    
    latency = round((time.time() - start_time) * 1000, 2)
    return {
        "nosql_result": {"docs": mock_docs, "metadata": {"query_hash": "abc987"}},
        "audit_log": [{"tool": "nl_nosql", "row_count": len(mock_docs), "latency_ms": latency}]
    }

async def vector_search_tool(state: RBIState) -> Dict[str, Any]:
    """Phase 4: Semantic Document Search."""
    start_time = time.time()
    
    # 1. Metadata pre-filter & 2. BM25 (Simulated 12ms)
    await asyncio.sleep(0.012)
    
    # 3. Dense Vector Search (Simulated 20ms)
    await asyncio.sleep(0.02)
    mock_chunks = [{"doc_id": "RBI_CIRC_2024", "text": "KYC norms updated...", "score": 0.92}]
    
    latency = round((time.time() - start_time) * 1000, 2)
    return {
        "vector_result": {"chunks": mock_chunks, "scores": [0.92]},
        "audit_log": [{"tool": "vector", "chunks_retrieved": len(mock_chunks), "latency_ms": latency}]
    }

# ==========================================
# PARALLEL EXECUTOR & JOIN (Multi-Hop)
# ==========================================
async def parallel_executor(state: RBIState) -> Dict[str, Any]:
    """
    Phase 4: Runs multiple data sources simultaneously for multi-hop queries.
    Uses an 800ms timeout guard per the spec.
    """
    sources = state.get("sources", [])
    tasks = []
    task_names = []
    
    # Build the task list based on requested sources
    if "sql" in sources:
        tasks.append(nl_sql_tool(state))
        task_names.append("sql")
    if "nosql" in sources:
        tasks.append(nl_nosql_tool(state))
        task_names.append("nosql")
    if "vector" in sources:
        tasks.append(vector_search_tool(state))
        task_names.append("vector")
        
    if not tasks:
        return {}

    # Fire them all simultaneously with an 800ms timeout
    try:
        results = await asyncio.wait_for(asyncio.gather(*tasks), timeout=0.8)
    except asyncio.TimeoutError:
        return {"error": "Parallel execution timed out", "audit_log": [{"tool": "parallel_executor", "status": "TIMEOUT"}]}
        
    # Merge the results from the parallel tasks back into a single state update dict
    merged_state_update = {"audit_log": []}
    for result in results:
        for key, value in result.items():
            if key == "audit_log":
                merged_state_update["audit_log"].extend(value)
            else:
                merged_state_update[key] = value
                
    return merged_state_update

def join_results(state: RBIState) -> Dict[str, Any]:
    """
    Phase 4: Joins results from SQL, NoSQL, and Vector into a single dataset.
    """
    # For the hackathon, we simulate an inner join by just combining the mock data 
    # and tagging it with provenance.
    joined = {
        "structured_data": state.get("sql_result", {}).get("rows", []),
        "unstructured_data": state.get("nosql_result", {}).get("docs", []),
        "context_docs": state.get("vector_result", {}).get("chunks", [])
    }
    
    return {"joined_result": joined}