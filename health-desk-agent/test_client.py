import requests
import json
from datetime import date

BASE_URL = "http://localhost:8000"
API_V1_PREFIX = "/api/v1"

def call_endpoint(method, path, data=None):
    url = f"{BASE_URL}{path}"
    print(f"\n--- Calling {method.upper()} {url} ---")
    try:
        if method == "get":
            response = requests.get(url)
        elif method == "post":
            response = requests.post(url, json=data)
        elif method == "put":
            response = requests.put(url, json=data)
        elif method == "delete":
            response = requests.delete(url)
        else:
            print(f"Unsupported method: {method}")
            return

        response.raise_for_status()  # Raise an exception for HTTP errors
        print("Status Code:", response.status_code)
        print("Response:", json.dumps(response.json(), indent=2))
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error connecting to the API: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print("Error Response:", json.dumps(e.response.json(), indent=2))
        return None

def test_root_endpoint():
    print("\n=== Testing Root Endpoint ===")
    call_endpoint("get", "/")

def test_services_endpoint():
    print("\n=== Testing Services Endpoint ===")
    location_data = {
        "latitude": 34.052235,
        "longitude": -118.243683
    }
    call_endpoint("post", f"{API_V1_PREFIX}/services/find-nearby-services", location_data)

def test_triage_endpoint():
    print("\n=== Testing Triage Endpoint ===")
    symptoms_data = {
        "symptoms": "I have a headache and fever",
        "patient_id": "patient123"
    }
    call_endpoint("post", f"{API_V1_PREFIX}/triage/perform-triage", symptoms_data)

def test_referral_endpoint():
    print("\n=== Testing Referral Endpoint ===")
    referral_data = {
        "triage_output": {
            "condition": "Flu",
            "urgency": "Medium"
        },
        "patient_details": {
            "patient_id": "patient123",
            "latitude": 34.052235,
            "longitude": -118.243683
        }
    }
    call_endpoint("post", f"{API_V1_PREFIX}/referral/generate-referral", referral_data)

if __name__ == "__main__":
    print("Please ensure your FastAPI application is running on http://localhost:8000")
    input("Press Enter to start testing...")

    test_root_endpoint()
    test_services_endpoint()
    test_triage_endpoint()
    test_referral_endpoint()

    print("\n=== Basic client testing complete ===")
