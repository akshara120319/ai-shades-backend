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
        print(f"{version} models count: {len(models)}")
        if f"models/gemini-1.5-flash" in models:
            print(f"  - models/gemini-1.5-flash FOUND in {version}")
        else:
            print(f"  - models/gemini-1.5-flash NOT FOUND in {version}")
    except Exception as e:
        print(f"Error {version}: {e}")

check_version("v1")
check_version("v1beta")
