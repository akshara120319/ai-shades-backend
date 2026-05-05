import requests
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
url = f"https://generativelanguage.googleapis.com/v1/models?key={api_key}"

try:
    response = requests.get(url)
    print("V1 Models:")
    print(response.json())
except Exception as e:
    print(f"Error V1: {e}")

url_beta = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"
try:
    response = requests.get(url_beta)
    print("\nV1Beta Models:")
    print(response.json())
except Exception as e:
    print(f"Error V1Beta: {e}")
