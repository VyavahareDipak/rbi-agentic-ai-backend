import hashlib
import json
from typing import Optional, Dict, Any, List

class RedisCacheMock:
    def __init__(self):
        self._cache: Dict[str, str] = {}

    def _generate_key(self, prefix: str, data: Any) -> str:
        data_str = json.dumps(data, sort_keys=True)
        return f"{prefix}:{hashlib.md5(data_str.encode()).hexdigest()}"

    async def get_query_result(self, query_text: str) -> Optional[str]:
        key = self._generate_key("query_result", query_text)
        return self._cache.get(key)

    async def get_routing_cache(self, decomposition: Dict) -> Optional[Dict]:
        key = self._generate_key("route", decomposition)
        cached = self._cache.get(key)
        return json.loads(cached) if cached else None

    async def set_routing_cache(self, decomposition: Dict, routing_data: Dict) -> None:
        key = self._generate_key("route", decomposition)
        self._cache[key] = json.dumps(routing_data)

    # ==========================================
    # NEW PHASE 3 METHODS
    # ==========================================
    async def get_plan_cache(self, query_type: str, sources: List[str]) -> Optional[List[str]]:
        """Check Redis plan cache (0ms) - Pre-loaded with known DAGs"""
        sources_sorted = sorted(sources)
        
        # Hardcoded known patterns based on your HTML spec
        if query_type == "report" and sources_sorted == ["sql"]:
            return ["nl_sql_tool", "validator_node", "viz_tool", "synthesizer_agent"]
        elif query_type == "lookup" and sources_sorted == ["vector"]:
            return ["vector_search_tool", "synthesizer_agent"]
        elif query_type == "multi_hop" or len(sources) > 1:
            return ["parallel_executor", "join_results", "validator_node", "viz_tool", "synthesizer_agent"]
        elif query_type == "lookup" and sources_sorted == ["nosql"]:
            return ["nl_nosql_tool", "validator_node", "synthesizer_agent"]
            
        # If not hardcoded, check dynamic cache
        key = self._generate_key("plan", {"type": query_type, "src": sources_sorted})
        cached = self._cache.get(key)
        return json.loads(cached) if cached else None

    async def set_plan_cache(self, query_type: str, sources: List[str], plan: List[str]) -> None:
        """Store new novel plan in cache async (TTL 600s)"""
        key = self._generate_key("plan", {"type": query_type, "src": sorted(sources)})
        self._cache[key] = json.dumps(plan)

    async def get_dept_access_rules(self, dept: str) -> Dict[str, Any]:
        """Fetch dept access rules from Redis (0ms)"""
        if dept.lower() == "hr":
            return {"allowed_sources": ["vector"], "denied_fields": ["salary", "bank_account"]}
        return {"allowed_sources": ["sql", "nosql", "vector"], "denied_fields": []}

# Singleton instance
redis_client = RedisCacheMock()