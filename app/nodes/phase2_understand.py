import asyncio
import time
import json
from typing import Dict, Any
from app.graph.state import RBIState
from app.services.nlp_spacy import run_spacy_decomposition, run_slm_paraphrasing
from app.services.cache import redis_client
from app.services.llm_client import groq_client, L1_FAST_MODEL

async def decompose_and_paraphrase(state: RBIState) -> Dict[str, Any]:
    """
    Phase 2: Parallel execution of SpaCy, SLM Paraphrasing, and Cache Check.
    Target Latency: ~200ms total.
    """
    query = state.get("query", "")
    
    # 1. Define the async tasks
    spacy_task = run_spacy_decomposition(query)
    slm_task = run_slm_paraphrasing(query)
    cache_task = redis_client.get_query_result(query)
    
    # 2. Fire them simultaneously (asyncio.gather runs them all at once)
    decomposition, paraphrases, cache_hit = await asyncio.gather(
        spacy_task, 
        slm_task, 
        cache_task
    )
    
    # 3. Handle Cache Hit Short-Circuit
    if cache_hit:
        # If we have a cache hit, we populate the final response early.
        # We also pass a flag so the routing logic knows to skip the rest of the graph.
        return {
            "final_response": cache_hit,
            "decomposition": decomposition,
            "paraphrases": paraphrases,
            "query_type": "cache_hit" # Signal for downstream edges
        }
        
    return {
        "decomposition": decomposition,
        "paraphrases": paraphrases
    }

async def l2_classifier(state: RBIState) -> Dict[str, Any]:
    """
    Phase 2: L2 Classifier (5-150ms).
    Determines sources (sql, nosql, vector) and query_type.
    """
    # If the previous node found a cache hit, skip this classification
    if state.get("query_type") == "cache_hit":
        return {}

    start_time = time.time()
    decomposition = state.get("decomposition", {})
    query = state.get("query", "")
    
    # --- Step 1: Routing Cache Lookup (0ms) ---
    cached_route = await redis_client.get_routing_cache(decomposition)
    if cached_route:
        latency = round((time.time() - start_time) * 1000, 2)
        return {
            "sources": cached_route["sources"],
            "query_type": cached_route["query_type"],
            "audit_log": [{"node": "l2_classifier", "layer": "cache", "latency_ms": latency}]
        }

    # --- Step 2: Signal Rule Matching (5ms) ---
    # Apply fast heuristics before calling LLM
    query_lower = query.lower()
    
    if "circular" in query_lower or "report says" in query_lower:
        await redis_client.set_routing_cache(decomposition, {"sources": ["vector"], "query_type": "lookup"})
        latency = round((time.time() - start_time) * 1000, 2)
        return {"sources": ["vector"], "query_type": "lookup", "audit_log": [{"node": "l2", "layer": "rule", "latency_ms": latency}]}
        
    if "count" in query_lower or "sum" in query_lower:
        await redis_client.set_routing_cache(decomposition, {"sources": ["sql"], "query_type": "report"})
        latency = round((time.time() - start_time) * 1000, 2)
        return {"sources": ["sql"], "query_type": "report", "audit_log": [{"node": "l2", "layer": "rule", "latency_ms": latency}]}
        
    if "complaint" in query_lower or "alert" in query_lower:
        await redis_client.set_routing_cache(decomposition, {"sources": ["nosql"], "query_type": "lookup"})
        latency = round((time.time() - start_time) * 1000, 2)
        return {"sources": ["nosql"], "query_type": "lookup", "audit_log": [{"node": "l2", "layer": "rule", "latency_ms": latency}]}

    # --- Step 3: Single LLM Call Fallback (150ms) ---
    # If rules are inconclusive, use structured output from Groq
    system_prompt = (
        "Analyze the user query and extracted entities. "
        "Output ONLY a valid JSON object with two keys: "
        "'sources' (a list containing one or more of: 'sql', 'nosql', 'vector') and "
        "'query_type' (one of: 'report', 'lookup', 'viz', 'multi_hop'). "
        "SQL is for structured financial data. NoSQL is for unstructured logs/complaints. Vector is for documents/circulars."
    )
    
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": f"Query: {query}\nEntities: {decomposition.get('entities', [])}"}
            ],
            model=L1_FAST_MODEL,
            temperature=0.0,
            response_format={"type": "json_object"}
        )
        
        result_str = chat_completion.choices[0].message.content
        result = json.loads(result_str)
        
        sources = result.get("sources", ["vector"]) # safe defaults
        query_type = result.get("query_type", "lookup")
        
        # Step 4: Store in routing cache
        await redis_client.set_routing_cache(decomposition, {"sources": sources, "query_type": query_type})
        
        latency = round((time.time() - start_time) * 1000, 2)
        return {
            "sources": sources,
            "query_type": query_type,
            "audit_log": [{"node": "l2_classifier", "layer": "llm", "latency_ms": latency}]
        }
    except Exception as e:
        print(f"L2 Classifier Error: {e}")
        # Safe fallback
        return {"sources": ["vector"], "query_type": "lookup"}