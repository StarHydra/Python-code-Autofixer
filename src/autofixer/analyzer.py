import json
import time
from google import genai
from google.genai import types

def analyze_and_fix_code(code: str, api_key: str, model_name: str = "gemini-2.5-flash") -> dict:
    """
    Analyzes, fixes, and optimizes the given Python code using Gemini API.
    Includes retries and fallback models in case of demand spikes (503) or rate limits (429).
    """
    client = genai.Client(api_key=api_key)
    
    system_instruction = (
        "You are a seasoned veteran in Python programming, algorithms, and data structures. "
        "Your task is to analyze the provided Python source code.\n"
        "1. Identify all bugs, syntax errors, logical issues, or style violations (PEP 8).\n"
        "2. Fix all of these identified issues in the corrected code.\n"
        "3. Look for optimization opportunities, such as improving time/space complexity, "
        "using more efficient built-in data structures (e.g., set instead of list for lookups, deque instead of list for queues), "
        "leveraging list/dict comprehensions, avoiding redundant calculations, and improving standard Python idioms.\n"
        "4. Provide the fully corrected and optimized code.\n"
        "5. Output your analysis strictly as a JSON object."
    )
    
    schema = {
        "type": "OBJECT",
        "properties": {
            "has_errors": {"type": "BOOLEAN"},
            "errors": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "line": {"type": "INTEGER"},
                        "severity": {"type": "STRING"},
                        "description": {"type": "STRING"},
                        "fix": {"type": "STRING"}
                    },
                    "required": ["description", "fix"]
                }
            },
            "optimizations": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "description": {"type": "STRING"},
                        "rationale": {"type": "STRING"},
                        "complexity_before": {"type": "STRING"},
                        "complexity_after": {"type": "STRING"}
                    },
                    "required": ["description", "rationale"]
                }
            },
            "fixed_code": {"type": "STRING"}
        },
        "required": ["has_errors", "errors", "optimizations", "fixed_code"]
    }

    prompt = f"Please analyze, fix, and optimize the following Python source code:\n\n```python\n{code}\n```"

    candidate_models = [model_name, "gemini-2.5-pro", "gemini-3.5-flash", "gemini-3.1-flash-lite"]
    models_to_try = list(dict.fromkeys(candidate_models))  # de-dupe while preserving order
    
    last_error = None
    
    for model in models_to_try:
        for attempt in range(2):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_schema=schema,
                        temperature=0.1,
                    )
                )
                return json.loads(response.text)
            except Exception as e:
                last_error = e
                # Wait and retry (exponential backoff)
                time.sleep(3 * (attempt + 1))
                
    raise last_error if last_error else RuntimeError("Failed to call Gemini API after trying all fallback models")