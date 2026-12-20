
import os
import json
from pathlib import Path

import httpx


# 1. Load API key from .env
env_path = Path(__file__).resolve().parent.parent / ".env"

for line in env_path.read_text().splitlines():
    if line.startswith("GEMINI_API_KEY="):
        os.environ["GEMINI_API_KEY"] = line.split("=", 1)[1].strip()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY is missing from .env")


# 2. Define the API endpoint
url = (
    "https://generativelanguage.googleapis.com/"
    "v1beta/models/gemini-2.5-flash:generateContent"
)


# 3. Define request headers
headers = {
    "Content-Type": "application/json",
    "x-goog-api-key": api_key,
}


# 4. Define request body
payload = {
    "contents": [
        {
            "role": "user",
            "parts": [
                {"text": "Explain what an API is in two simple sentences."}
            ],
        }
    ]
}


# 5. Send HTTP POST request
response = httpx.post(
    url,
    headers=headers,
    json=payload,
    timeout=30.0,
)


# 6. Inspect the HTTP response
print("HTTP Status:", response.status_code)

response.raise_for_status()

data = response.json()

print("\nComplete JSON Response:")
print(json.dumps(data, indent=2, ensure_ascii=False))


# 7. Extract generated text
generated_text = data["candidates"][0]["content"]["parts"][0]["text"]

print("\nGenerated Answer:")
print(generated_text)


# 8. Inspect token usage
usage = data.get("usageMetadata", {})

print("\nToken Usage:")
print("Input tokens:", usage.get("promptTokenCount"))
print("Output tokens:", usage.get("candidatesTokenCount"))
print("Total tokens:", usage.get("totalTokenCount"))
