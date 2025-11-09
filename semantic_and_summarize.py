import json
import torch
# We use a try-except block here to prevent the entire script from crashing
# if the T5 model is not installed or cannot be loaded.
try:
    from transformers import T5ForConditionalGeneration, T5Tokenizer
    
    MODEL_ID = "t5-small"  
    device = torch.device("cpu")  # force CPU for stability

    # --- Model Loading Attempt ---
    model = T5ForConditionalGeneration.from_pretrained(MODEL_ID)
    tokenizer = T5Tokenizer.from_pretrained(MODEL_ID)
    model.to(device)
    MODEL_LOADED = True
    
except ImportError:
    # Error for missing libraries
    MODEL_LOADED = False
except Exception:
    # Catches common issues like network errors or OOM during download/load
    MODEL_LOADED = False


def rewrite_prompt_text(text: str) -> str:
    """Rewrite a given text into a shorter, optimized prompt."""
    
    if not MODEL_LOADED:
        # If the model failed to load globally, return the original text with an error marker
        return f"❌ Optimization Failed: Model not loaded. Returning original text. Original: {text}"
        
    try:
        # Prepare inputs
        inputs = tokenizer(
            "summarize: " + text, # The T5 instruction prefix
            return_tensors="pt",
            truncation=True,
            padding="longest"
        ).input_ids.to(device)

        # Generate optimized version
        outputs = model.generate(
            inputs,
            max_length=120,
            num_beams=4,
            length_penalty=1.5,
            early_stopping=True
        )

        return tokenizer.decode(outputs[0], skip_special_tokens=True)
        
    except Exception as e:
        # Catch errors during generation (e.g., OOM or RuntimeError)
        return f"❌ Optimization Failed: T5 generation error. Returning original text. Error: {type(e).__name__}: {str(e)}. Original: {text}"


def generate_summary(json_path: str) -> str:
    """Read AST JSON, merge tokens, and return optimized summary text."""
    try:
        with open(json_path, "r") as f:
            ast = json.load(f)
    except FileNotFoundError:
        return "❌ Error: AST JSON file not found (C parser failed)."
    except Exception as e:
        return f"❌ Failed to load or parse JSON file from NLC. Error: {e}"

    # Flatten all tokens into a single text
    sentences = [" ".join(s["tokens"]) for s in ast["sentences"]]
    text = " ".join(sentences)

    # Call the rewrite model
    return rewrite_prompt_text(text)