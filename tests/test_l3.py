import os
import sys
import json
import asyncio
import time

from app.nodes.phase3_plan import planner_agent
from app.graph.edges import route_sources

# Ensure Groq API key is set in your environment
# os.environ["GROQ_API_KEY"] = "gsk_your_actual_api_key_here"

async def run_phase3_tests():
    # Mock states representing the output of Phase 2
    test_cases = [
        {
            "name": "Test 1: Known Pattern -> SQL Report (Should hit Cache 0ms)",
            "state": {
                "query_type": "report", 
                "sources": ["sql"], 
                "dept": "risk"
            }
        },
        {
            "name": "Test 2: Known Pattern -> Vector Lookup (Should hit Cache 0ms)",
            "state": {
                "query_type": "lookup", 
                "sources": ["vector"], 
                "dept": "hr"
            }
        },
        {
            "name": "Test 3: Novel Pattern -> SQL Visualization (Should trigger Groq LLM ~200ms)",
            "state": {
                "query_type": "visualization", 
                "sources": ["sql"], 
                "dept": "management" # Not hardcoded in our cache mock, so it falls back to LLM
            }
        },
        {
            "name": "Test 4: Multi-Hop -> SQL + Vector (Should hit Cache 0ms)",
            "state": {
                "query_type": "multi_hop", 
                "sources": ["sql", "vector"], 
                "dept": "audit"
            }
        }
    ]

    print("🚀 Starting Phase 3 Planner Tests...\n")

    for i, test in enumerate(test_cases, 1):
        print(f"=================== {test['name']} ===================")
        state = test["state"]
        
        # ---------------------------------------------------------
        # NODE: Planner Agent
        # ---------------------------------------------------------
        t0 = time.time()
        plan_result = await planner_agent(state)
        t1 = time.time()
        
        # Update state with the generated plan
        state.update(plan_result)
        
        print(f"✅ Planner Agent (Took {round((t1-t0)*1000, 2)}ms)")
        print(f"   Execution Plan: {state.get('execution_plan')}")
        
        if state.get('audit_log'):
             print(f"   Planned via: {state.get('audit_log')[0]['layer'].upper()}")
             if 'dept_applied' in state.get('audit_log')[0]:
                 print(f"   Dept Rules Applied: {state.get('audit_log')[0]['dept_applied']}")
        
        # ---------------------------------------------------------
        # EDGE: Route Sources (Graph Logic)
        # ---------------------------------------------------------
        next_node = route_sources(state)
        print(f"🔀 Router Decision: Graph will next execute -> {next_node}")
        print("\n")

if __name__ == "__main__":
    asyncio.run(run_phase3_tests())