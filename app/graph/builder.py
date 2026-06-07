# File: app/graph/builder.py

from langgraph.graph import StateGraph, END
from app.graph.state import RBIState
from app.graph.edges import route_l1, route_sources, route_validator

from app.nodes.phase1_gate import l1_classifier
from app.nodes.phase2_understand import decompose_and_paraphrase, l2_classifier
from app.nodes.phase3_plan import planner_agent
from app.nodes.phase4_execute import (
    nl_sql_tool, nl_nosql_tool, vector_search_tool, 
    parallel_executor, join_results
)
from app.nodes.phase5_quality import validator_node
from app.nodes.phase6_output import viz_tool, synthesizer_agent, audit_logger, error_handler

# 1. Initialize Graph
workflow = StateGraph(RBIState)

# 2. Add Nodes
workflow.add_node("l1_classifier", l1_classifier)
workflow.add_node("decompose_and_paraphrase", decompose_and_paraphrase)
workflow.add_node("l2_classifier", l2_classifier)
workflow.add_node("planner_agent", planner_agent)
workflow.add_node("nl_sql_tool", nl_sql_tool)
workflow.add_node("nl_nosql_tool", nl_nosql_tool)
workflow.add_node("vector_search_tool", vector_search_tool)
workflow.add_node("parallel_executor", parallel_executor)
workflow.add_node("join_results", join_results)
workflow.add_node("validator_node", validator_node)
workflow.add_node("viz_tool", viz_tool)
workflow.add_node("synthesizer_agent", synthesizer_agent)
workflow.add_node("audit_logger", audit_logger)
workflow.add_node("error_handler", error_handler)

# 3. Set Entry
workflow.set_entry_point("l1_classifier")

# 4. Define Edges
workflow.add_conditional_edges("l1_classifier", route_l1)
workflow.add_edge("decompose_and_paraphrase", "l2_classifier")
workflow.add_edge("l2_classifier", "planner_agent")
workflow.add_conditional_edges("planner_agent", route_sources)
workflow.add_edge("nl_sql_tool", "validator_node")
workflow.add_edge("nl_nosql_tool", "validator_node")
workflow.add_edge("vector_search_tool", "validator_node")
workflow.add_edge("parallel_executor", "join_results")
workflow.add_edge("join_results", "validator_node")
workflow.add_conditional_edges("validator_node", route_validator)
workflow.add_edge("viz_tool", "synthesizer_agent")
workflow.add_edge("synthesizer_agent", "audit_logger")
workflow.add_edge("audit_logger", END)
workflow.add_edge("error_handler", END)

# Compile!
rbi_agent_app = workflow.compile()