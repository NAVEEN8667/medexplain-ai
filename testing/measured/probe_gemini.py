"""
probe_gemini.py - Probe Gemini API with a minimal test request and print raw response/error.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent.parent
ENV_PATH = REPO_ROOT / "code" / "backend" / ".env"
load_dotenv(ENV_PATH)

def probe():
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    print(f"API key configured: {api_key[:6]}...{api_key[-4:] if len(api_key)>10 else ''}")
    
    try:
        from google import genai
        from google.genai import types
        
        client = genai.Client(api_key=api_key)
        model_name = "gemini-2.5-flash"
        print(f"Probing model: {model_name}...")
        
        response = client.models.generate_content(
            model=model_name,
            contents="Hello, reply with 'OK'",
        )
        print("Probe SUCCESS! Response:")
        print(response.text)
    except Exception as exc:
        print("Probe FAILED! Raw exception details:")
        print(f"Type: {type(exc).__name__}")
        print(f"Message: {exc}")
        if hasattr(exc, "code"):
            print(f"Code: {exc.code}")
        if hasattr(exc, "status"):
            print(f"Status: {exc.status}")

if __name__ == "__main__":
    probe()
