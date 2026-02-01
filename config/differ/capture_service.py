from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from bs4 import BeautifulSoup
import time
from .models import HTMLSnapshot


def capture_html(url, wait_time=3):
    """Capture HTML with Windows-compatible Chrome setup"""
    
    chrome_options = Options()
    chrome_options.add_argument('--headless=new')
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--disable-software-rasterizer')
    chrome_options.add_argument('--disable-extensions')
    chrome_options.add_argument('--disable-logging')
    chrome_options.add_argument('--log-level=3')
    
    # Windows fix: Let Chrome auto-detect driver
    try:
        # Try with auto-detection first (works on most systems)
        driver = webdriver.Chrome(options=chrome_options)
    except Exception as e:
        print(f"Auto-detection failed: {e}")
        
        # Fallback: Try with webdriver-manager
        try:
            from webdriver_manager.chrome import ChromeDriverManager
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
        except Exception as e2:
            raise Exception(
                f"Chrome setup failed. Error: {e2}. "
                "Please install Chrome from https://www.google.com/chrome/"
            )
    
    try:
        print(f"Loading: {url}")
        driver.get(url)
        
        # Wait for page to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        time.sleep(wait_time)
        
        # Get HTML
        html_content = driver.page_source
        
        # Parse and clean
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Remove scripts to reduce noise
        for script in soup.find_all('script'):
            script.decompose()
        
        return str(soup)
        
    except Exception as e:
        raise Exception(f"Failed to capture {url}: {str(e)}")
    
    finally:
        try:
            driver.quit()
        except:
            pass


def store_snapshot(url):
    """Capture and save snapshot to database"""
    html = capture_html(url)
    snapshot = HTMLSnapshot.objects.create(
        url=url,
        html_content=html
    )
    return snapshot