"""
LLM judge for evaluating answer quality.
Uses Groq API for factuality and completeness scoring.
"""
import os
import requests

def judge_answer(question: str, answer: str) -> dict:
    """
    Judge answer quality using heuristic + Groq LLM.
    
    Returns dict with 'score' (0-1) and 'explanation'.
    """
    # Simple heuristic
    score = 0
    if len(answer) > 50:
        score += 0.3
    if "citation" in answer.lower() or "[" in answer:
        score += 0.2
    
    # Check if in mock mode or no API key
    mock = os.getenv("GROQ_MOCK", "0") == "1" or not os.getenv("GROQ_API_KEY")
    
    if mock:
        return {
            "score": round(min(1.0, score), 2),
            "explanation": "Heuristic judge (mock mode)."
        }
    
    # Real Groq API call
    try:
        api_key = os.getenv("GROQ_API_KEY")
        prompt = f"Question: {question}\nAnswer:\n{answer}\nRate 0..1 on factuality & completeness. Brief reason."
        
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": "llama-3.3-70b-versatile",
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.0,
                "max_tokens": 128
            },
            timeout=30
        )
        response.raise_for_status()
        
        txt = response.json()["choices"][0]["message"]["content"]
        
        # Naive parse: look for score in text
        num = 0.7
        for t in ["0.9", "0.8", "0.7", "0.6", "0.5", "0.4", "0.3", "0.2", "0.1", "0.0"]:
            if t in txt:
                num = float(t)
                break
        
        return {
            "score": num,
            "explanation": txt[:240]
        }
    except Exception as e:
        # Fallback to heuristic
        return {
            "score": round(min(1.0, score), 2),
            "explanation": f"Judge fallback: {str(e)}"
        }

