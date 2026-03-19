import requests
import json

# --- CONFIGURATION ---
# The URL where your new Dockerized Email API is running
API_URL = "http://localhost:5000/send-email"

# the super-secret API key you set in your .env file
API_KEY = "your-super-secret-production-key-12345"

# The headers required to securely talk to the API
HEADERS = {
    "Content-Type": "application/json",
    "x-api-key": API_KEY
}

# --- EXAMPLE 1: Sending the "Item Found" Template ---
def test_item_found_email():
    print("Testing 'Item Found' template email...")
    
    payload = {
        "to": "testuser@example.com",
        "template": "item_found",
        "data": {
            "user_name": "Goddy",
            "item_name": "Leather Wallet",
            "location": "Central Station, Platform 3",
            "claim_link": "https://lostandfound.com/claim/999"
        }
    }

    try:
        # We use a POST request to hit our new asynchronous endpoint
        response = requests.post(API_URL, headers=HEADERS, data=json.dumps(payload))
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}\n")
    except Exception as e:
        print(f"Failed to connect to API: {str(e)}")


# --- EXAMPLE 2: Sending the new "Welcome User" Template ---
def test_welcome_email():
    print("Testing 'Welcome User' template email...")

    payload = {
        "to": "newuser@example.com",
        "template": "welcome_user",
        "data": {
            "user_name": "Alice"
        }
    }

    try:
        response = requests.post(API_URL, headers=HEADERS, data=json.dumps(payload))
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}\n")
    except Exception as e:
        print(f"Failed to connect to API: {str(e)}")


if __name__ == "__main__":
    print("--- 🚀 Testing the Lost But Found Email Microservice ---\n")
    test_item_found_email()
    test_welcome_email()
    print("If you received 'Status Code: 202' and a 'Status: queued' message, the celery worker has successfully taken the job in the background!")
