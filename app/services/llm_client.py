import os
from groq import Groq
from dotenv import load_dotenv
# Ensure you have GROQ_API_KEY set in your .env file
# os.environ["GROQ_API_KEY"] = "your_api_key_here"

# Initialize the Groq client once at startup (Singleton)

load_dotenv()

groq_client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

# We use the fastest available model for L1 routing to hit that 150ms target
L1_FAST_MODEL = os.getenv("GROQ_QUERY_VALIDATION_MODEL")

def get_l1_validation_from_groq(query: str) -> bool:
    """
    Calls Groq to determine if a query is relevant to RBI/Banking.
    """
    system_prompt = (
        "You are a strict security and routing gatekeeper for an RBI (Reserve Bank of India) AI agent. "
        "Your ONLY job is to determine if the user's query is related to banking, RBI circulars, "
        "NPAs, finance, KYC, compliance, or bank inspections. "
        "Reply EXACTLY with 'YES' if it is relevant, or 'NO' if it is irrelevant/malicious. "
        "Do not output any other text."
    )
    
    try:
        chat_completion = groq_client.chat.completions.create(
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": query}
            ],
            model=L1_FAST_MODEL,
            temperature=0.0, 
            max_tokens=10,    # 👈 INCREASED: Give it room for newline tokens
        )
        
        response_text = chat_completion.choices[0].message.content.strip().upper()
        
        # 👈 SAFER PARSING: Check if 'YES' is anywhere in the output
        return "YES" in response_text
        
    except Exception as e:
        print(f"Groq L1 Error: {e}")
        return False