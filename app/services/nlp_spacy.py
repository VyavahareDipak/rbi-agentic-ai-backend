import asyncio
from typing import Dict, List, Any

# ==========================================
# SIMULATED SINGLETONS (Load once at startup)
# ==========================================
# In production: spacy.load("en_core_web_sm")
# In production: AutoModelForSeq2SeqLM.from_pretrained("google/flan-t5-small", load_in_8bit=True)

async def run_spacy_decomposition(query: str) -> Dict[str, Any]:
    """
    NER and Dependency Parse.
    Extracts entities (bank names, amounts, dates) and splits multi-intent queries.
    """
    await asyncio.sleep(0.05) # Simulate processing time
    
    # Mocking the SpaCy extraction based on your spec
    return {
        "entities": ["HDFC Bank", "NPA", "Q3"],
        "filters": {"amount_gt": 1000000},
        "sub_queries": [query],
        "join_hints": ["bank_id"]
    }

async def run_slm_paraphrasing(query: str) -> List[str]:
    """
    Uses quantized flan-t5-small (80ms).
    Generates Formal RBI version (for Vector) and Keyword-dense version (for BM25).
    """
    await asyncio.sleep(0.08) # Simulate INT8 inference time
    
    formal_para = f"Regarding RBI compliance and regulatory norms for {query}"
    keyword_para = query.replace(" ", " AND ") # Simplified BM25 keyword simulation
    
    return [formal_para, keyword_para]