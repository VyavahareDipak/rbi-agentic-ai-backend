import asyncio
import json
import os
import sys

# Ensure our app modules can be found
# sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from app.graph.builder import rbi_agent_app

# Make sure your Groq key is set!
# os.environ["GROQ_API_KEY"] = "gsk_your_actual_key_here"

async def run_full_pipeline():
    # A complex, multi-hop query to test the full power of the graph
    test_query = "What is the total count of NPA accounts above 1000000 for ICICI, and what does the latest RBI circular say about it?"
    
    print(f"\n🚀 [START] Dispatching Query: '{test_query}'\n")
    print("="*60)
    
    initial_state = {
        "query": test_query,
        "dept": "risk_management",
        "session_id": "test_sess_001",
        "audit_log": []
    }

    # We use astream() to stream the output of each node as it finishes!
    async for event in rbi_agent_app.astream(initial_state):
        for node_name, state_update in event.items():
            print(f"✅ [NODE EXECUTED]: {node_name.upper()}")
            
            # Print interesting updates based on which node just ran
            if node_name == "l1_classifier":
                print(f"   -> Valid: {state_update.get('is_valid')}")
            elif node_name == "l2_classifier":
                print(f"   -> Sources targeted: {state_update.get('sources')}")
                print(f"   -> Query type: {state_update.get('query_type')}")
            elif node_name == "planner_agent":
                print(f"   -> Execution Plan: {state_update.get('execution_plan')}")
            elif node_name in ["nl_sql_tool", "nl_nosql_tool", "vector_search_tool", "parallel_executor"]:
                print(f"   -> Data Retrieved! (Mocked)")
            elif node_name == "validator_node":
                print(f"   -> Validation: {state_update.get('validation_status')} (Confidence: {state_update.get('confidence')})")
            elif node_name == "viz_tool":
                viz = state_update.get('viz_spec')
                print(f"   -> Chart generated: {'Yes' if viz else 'No'}")
            elif node_name == "synthesizer_agent":
                print(f"\n💬 [FINAL AI RESPONSE]:\n   {state_update.get('final_response')}\n")
            
            print("-" * 60)

    print("\n🏁 [END] Pipeline execution finished.")

if __name__ == "__main__":
    asyncio.run(run_full_pipeline())