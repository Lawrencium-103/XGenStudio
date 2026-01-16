"""
LLM Utilities for XGen Studio
Handles OpenRouter (LLaMA) and Groq (Fast Mode) integrations.
"""

import os
import requests
import random
from typing import Optional, Dict, Any, List
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

OPENROUTER_ENDPOINT = "https://openrouter.ai/api/v1/chat/completions"
GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"

def call_llm(
    system_prompt: str,
    user_prompt: str,
    model: str = "meta-llama/llama-3.1-405b-instruct:free", # Default to LLaMA via OpenRouter
    use_groq: bool = False,
    temperature: float = 0.7,
    max_tokens: int = 1000
) -> Optional[str]:
    """
    General LLM call wrapper supporting both OpenRouter and Groq.
    """
    
    if use_groq:
        if not GROQ_API_KEY:
            # Fallback to OpenRouter if Groq key missing
            use_groq = False
        else:
            headers = {
                "Authorization": f"Bearer {GROQ_API_KEY}",
                "Content-Type": "application/json"
            }
            # Map common names or use specific groq model
            groq_model = "llama-3.3-70b-versatile" if "llama" in model.lower() else "mixtral-8x7b-32768"
            payload = {
                "model": groq_model,
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            endpoint = GROQ_ENDPOINT
    
    if not use_groq:
        if not OPENROUTER_API_KEY:
            print("❌ Error: OPENROUTER_API_KEY is missing or empty in .env")
            return f"[Error: Missing API Key]"
        
        # Ensure we use a valid model name (sometimes free models rename)
        if ":free" in model:
            # Try a slightly more stable free model identifier if needed, 
            # but keep the requested one as primary.
            pass

        headers = {
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://xgenstudio.local",
            "X-Title": "XGen Studio"
        }
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            "temperature": temperature,
            "max_tokens": max_tokens
        }
        endpoint = OPENROUTER_ENDPOINT

    try:
        response = requests.post(endpoint, headers=headers, json=payload, timeout=60)
        if response.status_code != 200:
            error_msg = f"LLM API Error {response.status_code}: {response.text}"
            print(f"❌ {error_msg}")
            return f"[Error: {error_msg}]"
            
        result = response.json()
        if "choices" not in result or not result["choices"]:
            print(f"❌ Unexpected API Response: {result}")
            return "[Error: No content in API response]"
            
        return result["choices"][0]["message"]["content"].strip()
    except Exception as e:
        error_msg = f"Exception during LLM call: {str(e)}"
        print(f"❌ {error_msg}")
        return f"[Error: {error_msg}]"

def get_random_seed() -> str:
    """Generates a random seed string to inject variety."""
    return f"[Style Mutation: {random.randint(1000, 9999)}]"
