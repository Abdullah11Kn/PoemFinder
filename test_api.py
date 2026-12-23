import requests
import json

API_URL = "http://localhost:8000/api/raw-answer"

def test_request(name, payload):
    print(f"\n--- Testing {name} ---")
    try:
        response = requests.post(API_URL, json=payload)
        print(f"Status: {response.status_code}")
        try:
            print(f"Response: {json.dumps(response.json(), indent=2, ensure_ascii=False)}")
        except:
            print(f"Response (Text): {response.text[:200]}...")
    except Exception as e:
        print(f"Request failed: {e}")

# 1. Valid request
test_request("Valid Request", {"query": "test", "model": "iKhalid/ALLaM:7b"})

# 2. Empty query
test_request("Empty Query", {"query": "", "model": "iKhalid/ALLaM:7b"})

# 3. Missing query
test_request("Missing Query", {"model": "iKhalid/ALLaM:7b"})

# 4. Invalid model
test_request("Invalid Model", {"query": "test", "model": "invalid-model"})
