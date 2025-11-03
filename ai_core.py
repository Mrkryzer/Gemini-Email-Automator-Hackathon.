# ai_core.py - FINAL WORKING CODE

import os
import json
from google import genai
from google.genai import types

# --- 1. SYSTEM PROMPT ---
SYSTEM_PROMPT = """
You are an expert AI Email Assistant named 'AutoDraft'. 
Your task is to analyze a customer email and generate a complete, structured response for a human agent.

Follow these rules STRICTLY:
1. CATEGORIZE the email as one of: Complaint, Query, Feedback, or Request.
2. EXTRACT the top 3 Key Issues.
3. Determine if the email is URGENT (True/False). Urgency is based on security issues, financial loss, or system outages.
4. GENERATE 3 Response Drafts (Formal, Friendly, Apologetic). Each draft MUST address all Key Issues.

Output your response ONLY as a single, valid JSON object, strictly following the JSON SCHEMA below.
"""

# --- 2. JSON SCHEMA (Corrected for Pydantic Validation) ---
JSON_SCHEMA = """
{
  "type": "object",
  "properties": {
    "category": {
      "type": "string"
    },
    "key_issues": {
      "type": "array",
      "items": {
        "type": "string"
      },
      "minItems": 3,
      "maxItems": 3
    },
    "is_urgent": {
      "type": "boolean"
    },
    "response_drafts": {
      "type": "object",
      "properties": {
        "formal": { "type": "string" },
        "friendly": { "type": "string" },
        "apologetic": { "type": "string" }
      },
      "required": ["formal", "friendly", "apologetic"]
    }
  },
  "required": ["category", "key_issues", "is_urgent", "response_drafts"]
}
"""

def generate_email_response(email_text):
    """Sends email text to the LLM for structured analysis and generation."""
    
    # Check for API Key presence
    if not os.environ.get("GEMINI_API_KEY"):
         return {"error": "API Client Setup Failed: Missing GEMINI_API_KEY environment variable.", 
                 "message": "Please ensure you run 'set GEMINI_API_KEY=YOUR_KEY' in the terminal."}

    try:
        client = genai.Client() 
    except Exception as e:
        return {"error": f"API Client Setup Failed: {e}", "message": "Failed to initialize Gemini Client."}

    # Combine System and User instruction into one prompt
    full_prompt = (
        SYSTEM_PROMPT + 
        " JSON SCHEMA:\n" + JSON_SCHEMA + 
        "\n\nAnalyze the following customer email:\n---" + 
        email_text + 
        "\n---"
    )
    
    try:
        # Final, confirmed working API call structure
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                {"role": "user", "parts": [{"text": full_prompt}]}
            ],
            config=types.GenerateContentConfig(
                response_mime_type="application/json", 
                response_schema=json.loads(JSON_SCHEMA), 
            ),
        )
        
        structured_output = json.loads(response.text)
        return structured_output
    
    except json.JSONDecodeError as e:
        return {"error": f"JSON Parsing Failed: {e}", "message": f"Model did not return valid JSON. Raw output may be: {getattr(response, 'text', 'N/A')[:200]}..."}
    except Exception as e:
        return {"error": str(e), "message": "Failed during API call."}