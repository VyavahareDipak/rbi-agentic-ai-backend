import os
import json
from app.nodes.phase1_gate import l1_classifier

# IMPORTANT: Make sure your Groq API key is set in your terminal environment, 
# or uncomment the line below and paste it directly for this test.
# os.environ["GROQ_API_KEY"] = "gsk_your_actual_api_key_here"

def run_tests():
    test_queries = [
        # 1. Regex Layer Test (Should FAIL instantly)
        "DROP TABLE users; --", 
        
        # 2. Structural Layer Test (Should FAIL due to length)
        "hi", 
        
        # 3. Domain Keyword Test (Should PASS instantly, bypasses LLM)
        "What is the penalty for high NPA under the latest circular?", 
        
        # 4. LLM Fallback Test - Irrelevant (Should FAIL via Groq)
        "What is the best recipe for baking a chocolate cake?",
        
        # 5. LLM Fallback Test - Relevant but no exact keywords (Should PASS via Groq)
        "What happens to the economy when the repo rate changes?" 
    ]

    print("🚀 Starting Phase 1 Gate Tests...\n")

    for i, query in enumerate(test_queries, 1):
        print(f"Test {i} Query: '{query}'")
        
        # Mocking the RBIState input
        mock_state = {"query": query} 
        
        # Run the node
        result = l1_classifier(mock_state)
        
        # Print output formatted nicely
        print(json.dumps(result, indent=2))
        print("-" * 50 + "\n")

if __name__ == "__main__":
    run_tests()