# evaluator.py
"""
Run a target LM on a prompt. Supports:
- local model via transformers (AutoModelForCausalLM)
- Hugging Face Inference API (if local resources insufficient)
- Gemini API (New)

Usage:
    from evaluator import evaluate_prompt
    text = evaluate_prompt(prompt, model_config)
"""

import os
from typing import Dict
from transformers import AutoTokenizer, AutoModelForCausalLM, pipeline
import torch
import requests
# --- NEW IMPORTS ---
# Assuming gemini_client.py is available in the same directory
from openrouter_client import deepseek_chat 

# Configuration defaults
LOCAL_MODEL = "gpt2"
HF_INFERENCE_API = os.getenv("HF_API_TOKEN", None) 

_local_cached = {}

# --- Existing Helper Functions (omitted for brevity, keep them in your file) ---
def _load_local_model(model_id: str):
    # ... (Keep existing implementation) ...
    pass

def _call_hf_inference(prompt: str, model_id: str, max_new_tokens=200):
    # ... (Keep existing implementation) ...
    pass
# --- End of Existing Helper Functions ---


def evaluate_prompt(prompt: str, model_config: Dict):
    """
    Evaluates a prompt against a target model based on configuration.
    
    model_config: {
      "mode": "local", "hf", or "gemini",
      "model_id": "gpt2" or "gemini-2.5-flash" or "mistral/...", 
      "max_new_tokens": 200
    }
    """
    mode = model_config.get("mode", "local")
    model_id = model_config.get("model_id", LOCAL_MODEL)
    max_new_tokens = model_config.get("max_new_tokens", 200)

    if mode == "local":
        gen = _load_local_model(model_id)
        # pipeline returns list of dicts for text-generation
        out = gen(prompt, max_new_tokens=max_new_tokens, num_return_sequences=1)
        if isinstance(out, list) and "generated_text" in out[0]:
            return out[0]["generated_text"]
        # fallback
        return str(out)
        
    elif mode == "hf":
        return _call_hf_inference(prompt, model_id, max_new_tokens=max_new_tokens)
    
    # --- NEW GEMINI LOGIC ---
    elif mode == "gemini":
        try:
            # Note: We use max_tokens in the gemini_chat function
            return deepseek_chat(
                prompt=prompt, 
                model=model_id, 
                max_tokens=max_new_tokens # Use max_new_tokens as max_tokens
            )
        except Exception as e:
            # Return an error message if the API call fails
            return f"❌ Gemini API Error: {e}"

    else:
        # The ValueError that you were previously encountering is now correctly here
        raise ValueError(f"Unknown evaluation mode '{mode}' for model_config")