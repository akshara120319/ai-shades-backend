import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

def test_request(api_version, model_name):
    url = f"https://generativelanguage.googleapis.com/{api_version}/models/{model_name}:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    data = {"contents": [{"parts": [{"text": "Hello"}]}]}
    
    print(f"Testing {api_version} with {model_name}...")
    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 200:
            print(f"SUCCESS: {api_version} {model_name}")
            return True
        else:
            print(f"FAILED: {api_version} {model_name} - {response.status_code} - {response.text}")
            return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

# Try v1 with gemini-1.5-flash (User's current)
test_request("v1", "gemini-1.5-flash")

# Try v1beta with gemini-1.5-flash
test_request("v1beta", "gemini-1.5-flash")

# Try v1beta with gemini-flash-latest
test_request("v1beta", "gemini-flash-latest")

# Try v1 with gemini-2.0-flash (Available in v1 list)
test_request("v1", "gemini-2.0-flash")
