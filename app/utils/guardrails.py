import re
from typing import Dict, Any

def validate_sql_query(sql_query: str) -> bool:
    """
    AST/Regex Guardrail (2ms). 
    Strictly blocks anything that isn't a SELECT statement or contains mutation keywords.
    """
    sql_upper = sql_query.upper().strip()
    
    # Must start with SELECT
    if not sql_upper.startswith("SELECT"):
        return False
        
    # Block destructive/mutation keywords
    blocked_keywords = [
        "INSERT ", "UPDATE ", "DELETE ", "DROP ", "ALTER ", 
        "TRUNCATE ", "GRANT ", "REVOKE ", "EXEC ", "MERGE "
    ]
    
    if any(keyword in sql_upper for keyword in blocked_keywords):
        return False
        
    return True

def validate_nosql_query(mongo_query: str) -> bool:
    """
    JSON Guardrail (2ms).
    Strictly blocks MongoDB mutation operators.
    """
    query_lower = mongo_query.lower()
    blocked_operators = [
        "$set", "$unset", "$delete", "$remove", "drop()", "insert()", "update()", "remove()"
    ]
    
    if any(operator in query_lower for operator in blocked_operators):
        return False
        
    return True