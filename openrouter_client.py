import os
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Fetch the Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise RuntimeError("GEMINI_API_KEY not found in .env file!")

# Configure Gemini client
genai.configure(api_key=GEMINI_API_KEY)

def deepseek_chat(prompt: str, model: str = "gemini-1.5-flash", max_tokens: int = 512):
    """
    Sends a prompt to Google's Gemini API and returns the model's response.
    """
    try:
        # Use the correct API for content generation
        model_instance = genai.GenerativeModel(model)
        response = model_instance.generate_content(prompt)

        # Check if response contains text
        if response and hasattr(response, "text") and response.text.strip():
            return response.text.strip()
        else:
            return "⚠️ API call succeeded but returned an empty or filtered response."
    
    except Exception as e:
        return f" API call failed: {e}"
