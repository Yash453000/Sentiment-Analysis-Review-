import requests
from bs4 import BeautifulSoup

url = "https://chromewebstore.google.com/detail/google-translate/aapbdbdomjkkjkaonfhkkikfgjllcleb"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
}

try:
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, 'html.parser')
    
    # Check for common review containers or text
    # Note: Class names are often obfuscated (e.g., 'ba-bc-Xb-K')
    # We'll look for specific text we know exists in reviews or just print the text content
    
    print(f"Status Code: {response.status_code}")
    print(f"Page Title: {soup.title.string}")
    
    # Try to find a review section
    # Searching for "Reviews" text
    reviews_header = soup.find(string="Reviews")
    if reviews_header:
        print("Found 'Reviews' section header.")
    else:
        print("'Reviews' section header NOT found.")

    # Print a snippet of the text to see if any review-like content is present
    print("\n--- Page Text Snippet ---")
    print(soup.get_text()[:1000])

except Exception as e:
    print(f"Error: {e}")
