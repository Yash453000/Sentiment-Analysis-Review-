import requests
import time
import sys

def verify_app():
    base_url = "http://127.0.0.1:5000"
    
    print("Waiting for server to start...")
    for i in range(10):
        try:
            response = requests.get(base_url)
            if response.status_code == 200:
                print("Server is up!")
                break
        except requests.exceptions.ConnectionError:
            time.sleep(1)
    else:
        print("Server failed to start.")
        sys.exit(1)

    # Verify Frontend
    print("Verifying Frontend...")
    response = requests.get(base_url)
    if "SENTIMENT" in response.text and "ANALYZER" in response.text:
        print("Frontend loaded successfully.")
    else:
        print("Frontend verification failed.")
        sys.exit(1)

    # Verify Backend API
    print("Verifying Backend API...")
    test_payload = {"url": "https://chromewebstore.google.com/detail/google-translate/aapbdbdomjkkjkaonfhkkikfgjllcleb"}
    try:
        response = requests.post(f"{base_url}/analyze", json=test_payload)
        if response.status_code == 200:
            data = response.json()
            print(f"API Response: {data}")
            if "score" in data and "breakdown" in data:
                print("API verification passed.")
            else:
                print("API returned invalid data structure.")
                sys.exit(1)
        else:
            print(f"API failed with status {response.status_code}: {response.text}")
            sys.exit(1)
    except Exception as e:
        print(f"API request failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    verify_app()
