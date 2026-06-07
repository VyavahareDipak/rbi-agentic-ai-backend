import re
import time
from typing import Dict, Any
from app.graph.state import RBIState
from app.services.llm_client import get_l1_validation_from_groq

# Step 1: Pre-compile regex for speed (0ms layer)
BLOCKED_PATTERNS = re.compile(r"(DROP\b|DELETE\b|UPDATE\b|INSERT\b|<script>|javascript:)", re.IGNORECASE)

# Step 3: RBI Domain Keywords
DOMAIN_KEYWORDS = {
    "bank", "npa", "fraud", "dpd", "penalty", "circular", 
    "kyc", "upi", "camels", "sarfaesi", "inspection"
}

def l1_classifier(state: RBIState) -> Dict[str, Any]:
    """
    Phase 1: Entry & Validation Gate.
    Regex (0ms) -> Structural (1ms) -> Keyword (2ms) -> Groq LLM Fallback (~150ms).
    """
    start_time = time.time()
    query = state.get("query", "").strip()
    
    # --- Step 1: Regex Layer ---
    if BLOCKED_PATTERNS.search(query):
        return _fail_validation("Blocked by security rules.", "regex_match", start_time)

    # --- Step 2: Structural Check ---
    if len(query) < 5 or len(query) > 1000:
        return _fail_validation("Query length must be between 5 and 1000 characters.", "length_check", start_time)
        
    # --- Step 3: Domain Keyword Check ---
    # Fast path: Skip the LLM entirely if we see obvious banking words
    query_lower = query.lower()
    # if any(keyword in query_lower for keyword in DOMAIN_KEYWORDS):
    #     return _pass_validation("domain_keyword", start_time)
        
    # --- Step 4: Groq LLM Fallback ---
    # Only hits this if the query is structurally sound but lacks obvious keywords
    is_valid_via_llm = get_l1_validation_from_groq(query)
    
    if is_valid_via_llm:
        return _pass_validation("llm_fallback", start_time)
    else:
        return _fail_validation("Query is outside the scope of RBI/Banking context.", "llm_fallback", start_time)


def _fail_validation(reason: str, layer: str, start_time: float) -> Dict[str, Any]:
    latency = round((time.time() - start_time) * 1000, 2)
    return {
        "is_valid": False,
        "invalid_reason": reason,
        "audit_log": [{"node": "l1_classifier", "result": "FAIL", "layer": layer, "latency_ms": latency}]
    }

def _pass_validation(layer: str, start_time: float) -> Dict[str, Any]:
    latency = round((time.time() - start_time) * 1000, 2)
    return {
        "is_valid": True,
        "invalid_reason": None,
        "audit_log": [{"node": "l1_classifier", "result": "PASS", "layer": layer, "latency_ms": latency}]
    }