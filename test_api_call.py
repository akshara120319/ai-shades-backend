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
            print(f"✅ Success!")
            return True
        else:
            print(f"❌ Failed: {response.text}")
            return False
    except Exception as e:
        print(f"Error: {e}")
        return False

# Try v1beta with gemini-1.5-flash
test_request("v1beta", "gemini-1.5-flash")

# Try v1 with gemini-2.0-flash
test_request("v1", "gemini-2.0-flash")

# Try v1beta with gemini-flash-latest
test_request("v1beta", "gemini-flash-latest")
