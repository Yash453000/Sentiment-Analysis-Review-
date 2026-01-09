import time
import logging
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def scrape_reviews(url):
    """
    Scrapes reviews from the given Google Chrome Store URL using Selenium.
    Returns a list of review strings.
    """
    options = Options()
    options.add_argument('--headless')
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-gpu')
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")

    driver = None
    reviews_data = []

    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=options)
        
        # Ensure we are on the reviews tab
        if "/reviews" not in url:
            reviews_url = url.rstrip('/') + "/reviews"
        else:
            reviews_url = url
            
        logging.info(f"Navigating to: {reviews_url}")
        driver.get(reviews_url)
        
        # Wait for body to be present
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        
        # Scroll to load more reviews
        # Scroll multiple times to trigger lazy loading
        for _ in range(3):
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(2)
            
        # Parse with BeautifulSoup
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        
        # Strategy 1: Look for specific review containers (common classes)
        # Note: Classes like 'ba-bc-Xb-K' are common but can change.
        # We will try to find containers that have star ratings.
        
        star_elements = soup.find_all(attrs={"aria-label": True})
        potential_reviews = []
        
        for star in star_elements:
            aria = star['aria-label'].lower()
            if "stars" in aria or "rated" in aria:
                # Traverse up to find the review container
                # Usually the text is a sibling or cousin of the rating
                container = star.parent
                for _ in range(4): # Go up a few levels
                    if container:
                        text = container.get_text(separator="\n").strip()
                        if len(text) > 20: # Minimal length
                            potential_reviews.append(text)
                        container = container.parent

        # Process potential reviews
        for text in potential_reviews:
            # Clean up text
            parts = text.split('\n')
            longest_part = ""
            for part in parts:
                part = part.strip()
                # Heuristic: Review text is usually the longest part that isn't metadata
                if len(part) > len(longest_part) and "stars" not in part.lower() and "helpful" not in part.lower():
                    longest_part = part
            
            if len(longest_part) > 10:
                reviews_data.append(longest_part)

        # Strategy 2: Fallback to generic paragraph search if Strategy 1 yields few results
        if len(reviews_data) < 3:
            logging.info("Strategy 1 yielded few results. Trying Strategy 2 (Generic Paragraphs).")
            paragraphs = soup.find_all('div') # Reviews are often in divs, not just p tags
            for p in paragraphs:
                text = p.get_text().strip()
                # Filter based on length and common keywords to exclude
                if 40 < len(text) < 1000:
                    if "helpful" not in text.lower() and "stars" not in text.lower() and "google" not in text:
                        reviews_data.append(text)

        # Deduplicate and sort by length
        reviews_data = list(set(reviews_data))
        reviews_data.sort(key=len, reverse=True)
        
        # Quality check
        if not reviews_data:
            logging.warning("No reviews found. Returning empty list.")
            return []

        logging.info(f"Successfully scraped {len(reviews_data)} reviews.")
        return reviews_data[:30] # Return top 30 reviews

    except Exception as e:
        logging.error(f"Scraping error: {e}")
        return []
    finally:
        if driver:
            driver.quit()

if __name__ == "__main__":
    # Test run
    test_url = "https://chromewebstore.google.com/detail/google-translate/aapbdbdomjkkjkaonfhkkikfgjllcleb"
    print(scrape_reviews(test_url))
