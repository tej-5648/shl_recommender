import json
import requests
import os

def test_health():
    res = requests.get("http://localhost:8000/health")
    print("Health check:", res.json())

def test_chat():
    payload = {
        "messages": [
            {"role": "user", "content": "I am hiring a Java developer. Do you have any assessments?"}
        ]
    }
    try:
        res = requests.post("http://localhost:8000/chat", json=payload)
        print("Chat response status:", res.status_code)
        print("Chat response JSON:", json.dumps(res.json(), indent=2))
    except Exception as e:
        print("Error during chat test:", e)

if __name__ == "__main__":
    print("Testing locally... Make sure uvicorn main:app --reload is running and GEMINI_API_KEY is exported.")
    test_health()
    test_chat()
