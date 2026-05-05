import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

def check_version(version):
    url = f"https://generativelanguage.googleapis.com/{version}/models?key={api_key}"
    try:
        response = requests.get(url)
        data = response.json()
        models = [m['name'] for m in data.get('models', [])]
        print(f"--- {version} models containing 'flash' ---")
        for m in models:
            if "flash" in m.lower():
                print(f"  - {m}")
    except Exception as e:
        print(f"Error {version}: {e}")

check_version("v1")
check_version("v1beta")
