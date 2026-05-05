import os
from main import get_color_suggestion

# Make sure env is loaded
from dotenv import load_dotenv
load_dotenv()

print("Testing get_color_suggestion()...")
result = get_color_suggestion()
print("Result:")
print(result)
