
import os
import json
import urllib.request
import urllib.error
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).with_name(".env"), override=True)

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("API key not found.")

url = (
    "https://generativelanguage.googleapis.com/"
    "v1beta/models/gemini-3.8-flash:generateContent"
)

payload = {
    "contents": [
        {
            "parts": [{"text": "Reply with OK"}]
        }
    ]
}

request = urllib.request.Request(
    url,
    data=json.dumps(payload).encode("utf-8"),
    headers={
        "Content-Type": "application/json",
        "x-goog-api-key": api_key
    },
    method="POST"
)

try:
    with urllib.request.urlopen(request) as response:
        result = json.loads(response.read())
        print("Gemini API connection successful!")
        print(result["candidates"][0]["content"]["parts"][0]["text"])

except urllib.error.HTTPError as error:
    print("HTTP Error:", error.code)
    print(error.read().decode())

except Exception as error:
    print("Error:", error)
