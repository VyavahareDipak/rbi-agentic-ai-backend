import os
import sys
import json
import asyncio
import time

# Add the project root to the Python path
# sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.nodes.phase2_understand import decompose_and_paraphrase, l2_classifier

# Ensure Groq API key is set
# os.environ["GROQ_API_KEY"] = "gsk_your_actual_api_key_here"

async def run_phase2_tests():
    test_queries = [
        # Test 1: Should trigger the SQL rule ("count")
        "What is the total count of NPA accounts above 1000000 in HDFC Bank?", 
        
        # Test 2: Should trigger the NoSQL rule ("complaint")
        "Show me recent fraud alerts and customer complaints for ICICI.", 
        
        # Test 3: Should trigger the Vector rule ("circular")
        "According to the latest RBI circular, what are the guidelines for KYC?",
        
        # Test 4: Complex query that forces the Groq LLM Fallback (no obvious rules)
        "Which banks have a high concentration of systemic risk right now?",
        
        # Test 5: EXACT duplicate of Test 1 to prove the Redis Cache Hit (0ms)
        "What is the total count of NPA accounts above 1000000 in HDFC Bank?"
    ]

    print("🚀 Starting Phase 2 Async Tests...\n")

    for i, query in enumerate(test_queries, 1):
        print(f"=================== TEST {i} ===================")
        print(f"Query: '{query}'\n")
        
        # Initialize the state
        state = {"query": query}
        
        # ---------------------------------------------------------
        # NODE 1: Decompose & Paraphrase (Parallel Execution)
        # ---------------------------------------------------------
        t0 = time.time()
        p2_result = await decompose_and_paraphrase(state)
        t1 = time.time()
        
        # Update state with new data
        state.update(p2_result)
        
        print(f"✅ Node 1: Decompose & Paraphrase (Took {round((t1-t0)*1000, 2)}ms)")
        print(f"   Entities found: {state.get('decomposition', {}).get('entities')}")
        print(f"   Paraphrases generated: {len(state.get('paraphrases', []))}")
        
        # ---------------------------------------------------------
        # NODE 2: L2 Classifier (Routing)
        # ---------------------------------------------------------
        t2 = time.time()
        routing_result = await l2_classifier(state)
        t3 = time.time()
        
        # Update state with routing data
        state.update(routing_result)
        
        print(f"✅ Node 2: L2 Classifier (Took {round((t3-t2)*1000, 2)}ms)")
        print(f"   Target Sources: {state.get('sources')}")
        print(f"   Query Type: {state.get('query_type')}")
        if state.get('audit_log'):
             print(f"   Routed via: {state.get('audit_log')[0]['layer'].upper()}")
        print("\n")

if __name__ == "__main__":
    # We must use asyncio.run() because our nodes are async
    asyncio.run(run_phase2_tests())