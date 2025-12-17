import os
import json
import re
import time
from typing import List, Dict
from dotenv import load_dotenv
from pydantic import BaseModel, ValidationError
from openai import OpenAI
from httpx import HTTPError  # simple network error type

# --------------------------------------------------
# ENV SETUP
# --------------------------------------------------
load_dotenv()

API_KEY = os.getenv("PERPLEXITY_API_KEY")
if not API_KEY:
    raise ValueError("PERPLEXITY_API_KEY not found in .env file")

client = OpenAI(
    api_key=API_KEY,
    base_url="https://api.perplexity.ai"
)

# --------------------------------------------------
# RESPONSE SCHEMA
# --------------------------------------------------
class ProviderResponse(BaseModel):
    cleaned_data: Dict
    issues: List[str]
    accuracy_score: int

# --------------------------------------------------
# SIMPLE IN-MEMORY CACHE
# --------------------------------------------------
CACHE = {}

# --------------------------------------------------
# SAFE JSON EXTRACTION
# --------------------------------------------------
def extract_json_safely(text: str) -> dict:
    """
    Extract first valid JSON object from model output
    """
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        raise ValueError("No JSON object found")

    return json.loads(match.group())

# --------------------------------------------------
# PERPLEXITY CALL WITH RETRY + BACKOFF
# --------------------------------------------------
def call_perplexity_with_retry(prompt: str, retries: int = 5, wait: int = 30):
    last_error = None
    for attempt in range(retries):
        try:
            resp = client.chat.completions.create(
                model="sonar-pro",  # or e.g. "sonar-medium-online"
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are an AI healthcare data cleaner. "
                            "Always respond ONLY with a single valid JSON object, "
                            "with no extra text, markdown, or explanation."
                        ),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                max_tokens=700,
            )
            return resp
        except HTTPError as e:
            last_error = e
            if attempt == retries - 1:
                raise
            print(f"⚠️ Perplexity request failed. Retrying in {wait} seconds...")
            time.sleep(wait)

    # Should not reach here unless all retries failed
    raise last_error

# --------------------------------------------------
# CORE CLEANING AGENT
# --------------------------------------------------
def clean_provider(provider: dict) -> ProviderResponse:
    # ---------- CACHE CHECK ----------
    cache_key = json.dumps(provider, sort_keys=True)
    if cache_key in CACHE:
        return CACHE[cache_key]

    prompt = f"""
Input provider record:
{provider}

Tasks:
1. Fix incorrect or incomplete addresses.
2. Normalize phone numbers (Indian format if possible).
3. Standardize medical specialties.
4. Identify missing or suspicious fields.
5. Assign an accuracy score from 0 to 100.

Return ONLY a JSON object in this exact format, with no extra text:

{{
  "cleaned_data": {{}},
  "issues": [],
  "accuracy_score": 0
}}
"""

    try:
        response = call_perplexity_with_retry(prompt)
        text = response.choices[0].message.content
        data = extract_json_safely(text)

        result = ProviderResponse(
            cleaned_data=data.get("cleaned_data", provider),
            issues=data.get("issues", []),
            accuracy_score=int(data.get("accuracy_score", 0)),
        )

        CACHE[cache_key] = result
        return result

    # ---------- FALLBACK ----------
    except (HTTPError, json.JSONDecodeError, ValidationError, ValueError) as e:
        fallback = ProviderResponse(
            cleaned_data=provider,
            issues=[f"AI fallback used: {str(e)}"],
            accuracy_score=50,
        )

        CACHE[cache_key] = fallback
        return fallback

# --------------------------------------------------
# LOCAL TEST
# --------------------------------------------------
if __name__ == "__main__":
    sample_provider = {
        "name": "Dr. Amit Sharma",
        "address": "Near City Mall",
        "phone": "987654",
        "specialty": "heart doctor",
        "license": ""
    }

    result = clean_provider(sample_provider)

    print("\nCLEANED DATA:")
    print(json.dumps(result.cleaned_data, indent=2))

    print("\nISSUES:")
    print(result.issues)

    print("\nACCURACY SCORE:")
    print(result.accuracy_score)