import os
import logging
import google.generativeai as genai

logger = logging.getLogger(__name__)

def get_gemini_model(model_name: str = "gemini-2.0-flash", api_key: str = None):
    """
    Initialize and return a Gemini GenerativeModel with the given model_name.
    Resolves api_key from args, then environment variables (GEMINI_API_KEY or GOOGLE_API_KEY).
    """
    key = api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not key:
        logger.error("Gemini API Key is missing. Neither GEMINI_API_KEY nor GOOGLE_API_KEY is configured.")
        raise ValueError("Gemini API Key not found. Please set GEMINI_API_KEY in a .env file or input it in the UI.")
    
    genai.configure(api_key=key)
    logger.info(f"Initialized GenAI with model {model_name}")
    return genai.GenerativeModel(model_name)
