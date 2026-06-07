import operator
from typing import TypedDict, Annotated, Literal, List, Dict, Optional, Any

class RBIState(TypedDict):
    query: str
    dept: str
    session_id: str
    is_valid: bool
    invalid_reason: Optional[str]
    decomposition: Dict[str, Any]
    paraphrases: List[str]
    sources: List[str]
    query_type: str
    execution_plan: List[str]
    sql_result: Optional[Dict[str, Any]]
    nosql_result: Optional[Dict[str, Any]]
    vector_result: Optional[Dict[str, Any]]
    joined_result: Optional[Dict[str, Any]]
    validation_status: str
    confidence: float
    viz_spec: Optional[Dict[str, Any]]
    final_response: str
    # audit_log uses operator.add so each node can append its own events
    audit_log: Annotated[List[Dict[str, Any]], operator.add]
    error: Optional[str]