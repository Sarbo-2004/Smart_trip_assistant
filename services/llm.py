import os
import json
import re
import google.generativeai as genai
from dotenv import load_dotenv

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.1-flash-lite")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)


def get_model():
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing in .env file")

    return genai.GenerativeModel(MODEL_NAME)


def llm_text(prompt: str) -> str:
    try:
        model = get_model()
        response = model.generate_content(prompt)

        if response and hasattr(response, "text") and response.text:
            return response.text.strip()

        return "__LLM_ERROR__ Gemini returned an empty response"

    except Exception as e:
        return f"__LLM_ERROR__ {str(e)}"


def extract_json(text: str):
    if not text:
        return {
            "_llm_error": "Gemini returned empty text"
        }

    if text.startswith("__LLM_ERROR__"):
        return {
            "_llm_error": text.replace("__LLM_ERROR__", "").strip()
        }

    cleaned = text.strip()

    if cleaned.startswith("```json"):
        cleaned = cleaned.replace("```json", "").replace("```", "").strip()
    elif cleaned.startswith("```"):
        cleaned = cleaned.replace("```", "").strip()

    try:
        return json.loads(cleaned)
    except Exception:
        pass

    match = re.search(r"\{[\s\S]*\}", cleaned)

    if match:
        try:
            return json.loads(match.group(0))
        except Exception as e:
            return {
                "_llm_error": f"Gemini response was not valid JSON. Error: {str(e)}. Raw response: {text}"
            }

    return {
        "_llm_error": f"No JSON found in Gemini response. Raw response: {text}"
    }


def llm_json(prompt: str) -> dict:
    text = llm_text(prompt)
    return extract_json(text)