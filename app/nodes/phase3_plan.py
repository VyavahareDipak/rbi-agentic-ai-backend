import time
import json
from typing import Dict, Any
from app.graph.state import RBIState
from app.services.cache import redis_client
from app.services.llm_client import groq_client, L1_FAST_MODEL

async def planner_agent(state: RBIState) -> Dict[str, Any]:
    """
    Phase 3: Planner Agent.
    Plan Cache Lookup (0ms) -> Novel LLM Planning (200ms) -> Execution DAG.
    """
    # If cache hit in Phase 2, we don't need to plan
    if state.get("query_type") == "cache_hit":
        return {}

    start_time = time.time()
    sources = state.get("sources", [])
    query_type = state.get("query_type", "lookup")
    dept = state.get("dept", "general")
    
    # 1. Fetch Plan Cache & Dept Rules (Simultaneous 0ms)
    cached_plan = await redis_client.get_plan_cache(query_type, sources)
    dept_rules = await redis_client.get_dept_access_rules(dept)
    
    # Note: Dept rules are processed here so that Phase 4 tools can securely read them 
    # directly from their state execution context if needed.
    
    if cached_plan:
        latency = round((time.time() - start_time) * 1000, 2)
        return {
            "execution_plan": cached_plan,
            "audit_log": [{"node": "planner", "layer": "cache", "latency_ms": latency, "dept_applied": dept}]
        }
        
    # 2. LLM Planning (Novel patterns only)
    system_prompt = (
        "You are the RBI Agentic AI Execution Planner. Based on the given query type and sources, "
        "output a JSON object with a single key 'execution_plan'. "
        "The value MUST be an ordered list of tool strings representing the execution DAG. "
        "Valid tools to choose from: 'nl_sql_tool', 'nl_nosql_tool', 'vector_search_tool', "
        "'parallel_executor', 'join_results', 'validator_node', 'viz_tool', 'synthesizer_agent'."
    )
    
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Query Type: {query_type}\nSources: {sources}"}
            ],
            model=L1_FAST_MODEL,
            temperature=0.0,
            response_format={"type": "json_object"}
        )
        
        result_str = chat_completion.choices[0].message.content
        result = json.loads(result_str)
        execution_plan = result.get("execution_plan", ["vector_search_tool", "synthesizer_agent"])
        
        # 3. Store new plan in cache
        await redis_client.set_plan_cache(query_type, sources, execution_plan)
        
        latency = round((time.time() - start_time) * 1000, 2)
        return {
            "execution_plan": execution_plan,
            "audit_log": [{"node": "planner", "layer": "llm", "latency_ms": latency}]
        }
    except Exception as e:
        print(f"Planner Agent Error: {e}")
        # Secure fallback for audit consistency
        return {
            "execution_plan": ["vector_search_tool", "synthesizer_agent"],
            "audit_log": [{"node": "planner", "layer": "fallback_error", "latency_ms": 0.0}]
        }