import os
import sys

# Ensure our app modules can be found
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.graph.builder import rbi_agent_app

def generate_diagram():
    print("🎨 Generating workflow diagram...")
    
    # Get the graph visualization as a PNG byte array
    graph_image_bytes = rbi_agent_app.get_graph().draw_mermaid_png()
    
    # Save it to your local directory
    output_path = "rbi_workflow_diagram.png"
    with open(output_path, "wb") as f:
        f.write(graph_image_bytes)
        
    print(f"✅ Diagram successfully saved to: {output_path}")

if __name__ == "__main__":
    generate_diagram()