import requests
import os
from dotenv import load_dotenv
import time

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

models_to_test = [
    "gemini-2.5-flash",
    "gemini-flash-lite-latest",
    "gemini-2.0-flash-lite",
    "gemini-3-flash-preview",
    "gemini-2.0-flash" 
]

def test_model(model_name):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
    headers = {"Content-Type": "application/json"}
    data = {"contents": [{"parts": [{"text": "Hello, this is a test string."}]}]}
    
    print(f"Testing {model_name}...")
    try:
        response = requests.post(url, headers=headers, json=data)
        if response.status_code == 200:
            print(f"SUCCESS! {model_name} is working.")
            return True
        else:
            print(f"FAILED ({response.status_code}): {response.text[:200]}...")
            return False
    except Exception as e:
        print(f"ERROR: {e}")
        return False

for model in models_to_test:
    if test_model(model):
        print(f"\nWe should use: {model}")
        break
    time.sleep(1)
