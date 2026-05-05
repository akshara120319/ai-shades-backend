import requests
import io
import base64

print("Testing the /analyze endpoint...")

# A valid 1x1 pixel PNG
tiny_png_b64 = "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg=="
dummy_png = base64.b64decode(tiny_png_b64)

files = {
    'bright_image': ('bright.png', io.BytesIO(dummy_png), 'image/png'),
    'low_light_image': ('dark.png', io.BytesIO(dummy_png), 'image/png')
}

data = {
    'shade_preference': 'dark',
    'color_preference': 'navy blue',
    'room_type': 'Study Room'
}

url = 'http://127.0.0.1:8000/analyze'

try:
    response = requests.post(url, files=files, data=data)
    print(f"Status Code: {response.status_code}")
    if response.status_code == 200:
        print("Success! Response JSON:")
        import json
        print(json.dumps(response.json(), indent=2))
    else:
        print(f"Error Response: {response.text}")
except Exception as e:
    print(f"Integration fail: Is the uvicorn server running? ({e})")
