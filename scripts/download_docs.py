import os
import time
import logging
from urllib.parse import urljoin, urlparse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

BASE_URL = "https://docs.modular.com/mojo/manual/"
OUTPUT_DIR = "data/docs"

def setup_driver():
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    
    # Use webdriver_manager to automatically handle driver installation
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    return driver

def setup_directories():
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

def save_page_content(url, content):
    parsed = urlparse(url)
    path = parsed.path.strip("/").replace("/", "_")
    if not path or path.endswith("_"):
        path += "index"
    
    filename = f"{path}.html"
    filepath = os.path.join(OUTPUT_DIR, filename)
    
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        logging.info(f"Saved {filepath}")
        return True
    except Exception as e:
        logging.error(f"Failed to save {filepath}: {e}")
        return False

def is_valid_url(url):
    return "docs.modular.com/mojo" in url

def main():
    setup_directories()
    driver = setup_driver()
    
    # Start from manual root to get more links
    to_visit = [BASE_URL]
    visited = set()
    max_pages = 30 
    
    logging.info("Starting Selenium crawler for Mojo docs...")
    
    try:
        while to_visit and len(visited) < max_pages:
            url = to_visit.pop(0)
            if url in visited:
                continue
                
            logging.info(f"Visiting ({len(visited) + 1}/{max_pages}): {url}")
            
            try:
                driver.get(url)
                time.sleep(2)
                
                page_source = driver.page_source
                soup = BeautifulSoup(page_source, "html.parser")
                
                # Mojo docs likely use different main content container
                # Common ones: 'main', 'article', or Docusaurus specific classes
                content_div = soup.find("main") or \
                              soup.find("article") or \
                              soup.find("div", {"class": "theme-doc-markdown"}) or \
                              soup.find("div", {"class": "markdown"})
                              
                if content_div:
                    save_page_content(url, str(content_div))
                    visited.add(url)
                    
                    for a in soup.find_all("a", href=True):
                        href = a["href"]
                        full_url = urljoin(url, href)
                        full_url = full_url.split('#')[0].split('?')[0]
                        
                        if is_valid_url(full_url) and full_url not in visited and full_url not in to_visit:
                            to_visit.append(full_url)
                            
            except Exception as e:
                logging.error(f"Error visiting {url}: {e}")
                
    finally:
        driver.quit()
        logging.info("Crawler finished.")

if __name__ == "__main__":
    main()
