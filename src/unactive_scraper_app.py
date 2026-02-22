import sys
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
import pandas as pd
import time
import os

"""============================================================================"""
"""The website url must be added and the css selector must be found by yourself"""
"""============================================================================"""

WEBSITE_URL =""

# Try to use webdriver-manager for automatic driver management
try:
    from webdriver_manager.chrome import ChromeDriverManager
    USE_WEBDRIVER_MANAGER = True
except ImportError:
    USE_WEBDRIVER_MANAGER = False
    print("webdriver-manager not installed. Using system Chrome driver.")

def setup_driver():
    """Initialize Chrome driver with options"""
    chrome_options = Options()
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--disable-software-rasterizer')
    chrome_options.add_argument('--headless=new')
    chrome_options.add_argument('--disable-extensions')
    chrome_options.add_argument('--disable-crash-reporter')
    chrome_options.add_argument('--log-level=3')
    chrome_options.add_argument('--window-size=1920,1080')
    
    """==================================================="""
    """You're probably going to need Anti-detection method"""
    """==================================================="""
    
    # PERFORMANCE OPTIMIZATIONS
    chrome_options.add_argument('--disable-images')  # Don't load images
    chrome_options.add_argument('--blink-settings=imagesEnabled=false')
    chrome_options.page_load_strategy = 'eager'  # Don't wait for full page load
    
    # Disable unnecessary features
    prefs = {
        'profile.managed_default_content_settings.images': 2,  # Disable images
        'profile.default_content_setting_values.notifications': 2,  # Disable notifications
        'profile.managed_default_content_settings.stylesheets': 2,  # Disable CSS (optional)
    }
    chrome_options.add_experimental_option('prefs', prefs)

    driver = None
    try:
        if USE_WEBDRIVER_MANAGER:
            # Automatically download and manage Chrome driver
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=chrome_options)
        else:
            # Use system Chrome driver
            driver = webdriver.Chrome(options=chrome_options)
        
        # Set implicit wait (reduces explicit waits needed)
        driver.implicitly_wait(3)
        
        # Set page load timeout
        driver.set_page_load_timeout(30)
        
        return driver
    except Exception as e:
        print(f"Error setting up Chrome driver: {e}")
        print("\nTroubleshooting tips:")
        print("1. Make sure Chrome browser is installed")
        print("2. Install webdriver-manager: pip install webdriver-manager")
        print("3. Or download ChromeDriver manually from: https://chromedriver.chromium.org/")
        raise

def dismiss_popups(driver):
    """Handle cookie and sign-in popups - OPTIMIZED"""
    # Cookie popup
    try:
        cookie_button = WebDriverWait(driver, 2).until(  # Reduced from 3
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[id='cookie_button']"))
        )
        cookie_button.click()
        print("Cookie popup dismissed")
        time.sleep(0.5)  # Reduced from 1
    except:
        print("No cookie popup found or already dismissed")

    # Sign in popup
    try:
        close_button = WebDriverWait(driver, 2).until(  # Reduced from 3
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label*='popup_button']"))
        )
        close_button.click()
        print("Sign-in popup dismissed")
        time.sleep(0.5)  # Reduced from 1
    except:
        print("No sign-in popup found")

def search_city(driver, city_name):
    """Enter city name and select from autocomplete - OPTIMIZED"""
    print(f"\nEntering destination: {city_name}")
    search_box = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.NAME, "ss"))
    )
    
    search_box.send_keys(Keys.CONTROL + "a")
    search_box.send_keys(Keys.DELETE)
    time.sleep(0.3)  # Reduced from 0.5
    search_box.clear()
    search_box.send_keys(city_name)
    time.sleep(1.5)  # Reduced from 2

    # Select first suggestion
    try:
        print(f"Selecting {city_name} from autocomplete...")
        first_suggestion = WebDriverWait(driver, 5).until(  # Reduced from 6
            EC.element_to_be_clickable((By.CSS_SELECTOR, "li[class*='first_suggestion']"))
        )
        first_suggestion.click()
        print("Autocomplete suggestion clicked")
        time.sleep(1)  # Reduced from 2
    except:
        print("No autocomplete found, continuing with entered city name")
        time.sleep(0.5)  # Reduced from 1

def start_search(driver):
    """Click search button safely - OPTIMIZED"""
    print("\nStarting search...")

    # Wait for button
    search_button = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "button[type='search_button']"))
    )

    # Scroll into view
    driver.execute_script("arguments[0].scrollIntoView(true);", search_button)
    time.sleep(0.5)  # Reduced from 1

    try:
        # Try normal click
        search_button.click()
    except:
        print("Normal click failed, using JS click...")
        driver.execute_script("arguments[0].click();", search_button)

    print("Search button clicked")

def apply_filters(driver):
    """Apply hotel filter - OPTIMIZED"""
    try:
        print("\nWaiting for results page to load...")
        time.sleep(2)  # Reduced from 3
        
        # Try to filter by hotels only
        try:
            print("Attempting to filter by 'Hotels'...")
            hotel_filter = WebDriverWait(driver, 4).until(  # Reduced from 5
                EC.element_to_be_clickable((By.XPATH, "//div[contains(text(),'Hotels')]"))
            )
            hotel_filter.click()
            time.sleep(1.5)  # Reduced from 2
            print("Hotel filter applied")
        except:
            print("Hotel filter not found, continuing without it")
        
    except Exception as e:
        print(f"Filter application skipped: {str(e)}")

def scroll_and_load(driver, num_scrolls=3):
    """Scroll to load more results - OPTIMIZED"""
    print("\nWaiting for hotel results...")
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-testid='hotel_card']"))
    )
    time.sleep(1)  # Reduced from 2

    print("Scrolling to load more hotels...")
    scroll_pause_time = 1.5  # Reduced from 2
    previous_hotel_count = 0
    no_new_hotels_count = 0

    for scroll in range(num_scrolls):
        current_hotels = driver.find_elements(By.CSS_SELECTOR, "div[data-testid='hotel_card']")
        current_count = len(current_hotels)
        
        print(f"  Scroll {scroll + 1}/{num_scrolls}: {current_count} hotels loaded")
        
        if current_count == previous_hotel_count:
            no_new_hotels_count += 1
            
            if no_new_hotels_count >= 2:
                print("Reached end of results")
                break
        else:
            no_new_hotels_count = 0
            previous_hotel_count = current_count
        
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(scroll_pause_time)

    print("Finished scrolling, extracting data...")
    time.sleep(1)  # Reduced from 2

def extract_hotel_data(driver, city_name, starting_index=1):
    """Extract comprehensive hotel data from current page - OPTIMIZED"""
    results = []
    hotels = driver.find_elements(By.CSS_SELECTOR, "div[data-testid='hotel_card']")
    
    print(f"\nExtracting data from {len(hotels)} hotel cards...")

    for i, hotel in enumerate(hotels, 1):
        try:
            # OPTIMIZATION: Use find_elements instead of find_element + try/except
            # This is faster as it returns empty list instead of throwing exception
            
            # Hotel name (nom_hotel and name - both same)
            title_elements = hotel.find_elements(By.CSS_SELECTOR, "div[data-testid='hotel_name']")
            nom_hotel = title_elements[0].text if title_elements else "N/A"
            
            # Rating (note - the score like 9.2)
            rating_elements = hotel.find_elements(By.CSS_SELECTOR, "div[class*='rating']")
            note = rating_elements[0].text if rating_elements else "N/A"
            
            # Number of reviews (nombre_avis/nombre_note)
            review_elements = hotel.find_elements(By.CSS_SELECTOR, "div[class='number_rating']")
            nombre_note = review_elements[0].text if review_elements else "N/A"
            
            # URL (booking_url/link)
            link = "N/A"
            link_elements = hotel.find_elements(By.CSS_SELECTOR, "a[data-testid='hotel_link']")
            if link_elements:
                link = link_elements[0].get_attribute("href")
            else:
                fallback_links = hotel.find_elements(By.CSS_SELECTOR, "a")
                if fallback_links:
                    link = fallback_links[0].get_attribute("href")
            
            # Recommended units text (description)
            recommended_units_text = []
            
            recommended_elements = hotel.find_elements(By.CSS_SELECTOR, "div.description_card")
            if recommended_elements:
                try:
                    text = recommended_elements[0].text.strip()
                    if text:
                        lines = text.split("\n")
                        trimmed_lines = lines[3:-5]  # Automatically safe
                        cleaned_text = "\n".join(trimmed_lines)
                        recommended_units_text.append(cleaned_text)
                except Exception as e:
                    print(f"Error extracting recommended units: {e}")

            results.append({
                "global_index": starting_index + i - 1,
                "city": city_name,
                "nom_hotel": nom_hotel,
                "note": note,
                "nombre_avis": nombre_note,
                "recommended_units_text": "; ".join(recommended_units_text),
                "booking_url": link,
            })
            
            if i % 10 == 0:
                print(f"  Processed {i}/{len(hotels)} hotels...")
            
        except Exception as e:
            print(f"  Warning: Error extracting hotel {i}: {str(e)}")
            continue
    
    print(f"Successfully extracted {len(results)} hotels")
    return results

def get_next_global_index(csv_file):
    """Get the next global_index value from existing CSV - OPTIMIZED"""
    try:
        if os.path.exists(csv_file):
            # Only read the global_index column for better performance
            df = pd.read_csv(csv_file, usecols=['global_index'])
            if len(df) > 0:
                max_index = df['global_index'].max()
                return int(max_index) + 1
        return 1
    except Exception as e:
        print(f"Warning: Could not read global_index from CSV: {e}")
        return 1

def save_hotels_to_csv(hotels, csv_file='all_hotels.csv'):
    """Append scraped hotels to the main CSV file with all columns - OPTIMIZED"""
    try:
        if not hotels:
            print("\nNo hotels to save")
            return
        
        # Convert to absolute path and ensure directory exists
        csv_file = os.path.abspath(csv_file)
        csv_dir = os.path.dirname(csv_file)
        
        if csv_dir and not os.path.exists(csv_dir):
            os.makedirs(csv_dir, exist_ok=True)
            print(f"Created directory: {csv_dir}")
        
        print(f"\nSaving to: {csv_file}")
        
        # Define column order
        column_order = [
            "global_index", "city", "nom_hotel", "note", "nombre_avis", 
            "recommended_units_text", "booking_url"
        ]
        
        # Create DataFrame from new hotels with proper column order
        new_df = pd.DataFrame(hotels)
        new_df = new_df[column_order]  # Ensure column order
        
        # Load existing data if file exists
        if os.path.exists(csv_file):
            try:
                existing_df = pd.read_csv(csv_file)
                print(f"Loaded existing CSV with {len(existing_df)} hotels")
                
                # Ensure existing data has all columns
                for col in column_order:
                    if col not in existing_df.columns:
                        existing_df[col] = "N/A"
                
                existing_df = existing_df[column_order]  # Reorder existing columns
                
                # Get city name from new data
                city_name = hotels[0]['city']
                
                # OPTIMIZATION: Use vectorized operations instead of str methods
                city_lower = city_name.lower()
                city_mask = existing_df['city'].str.lower() == city_lower
                
                existing_df_other_cities = existing_df[~city_mask]
                existing_df_same_city = existing_df[city_mask]
                
                print(f"Existing hotels in {city_name}: {len(existing_df_same_city)}")
                print(f"Existing hotels in other cities: {len(existing_df_other_cities)}")
                
                # Remove duplicates within the NEW data only (by name)
                new_df_unique = new_df.drop_duplicates(subset=['nom_hotel'], keep='first')
                duplicates_in_new = len(new_df) - len(new_df_unique)
                if duplicates_in_new > 0:
                    print(f"Removed {duplicates_in_new} duplicates within new data")
                
                # Recalculate global_index to be sequential
                if len(existing_df_other_cities) > 0:
                    max_existing_index = existing_df_other_cities['global_index'].max()
                    new_df_unique['global_index'] = range(int(max_existing_index) + 1, 
                                                          int(max_existing_index) + 1 + len(new_df_unique))
                else:
                    new_df_unique['global_index'] = range(1, len(new_df_unique) + 1)
                
                # Combine: other cities + new unique hotels for this city
                combined_df = pd.concat([existing_df_other_cities, new_df_unique], ignore_index=True)
                
                print(f"Total hotels in database: {len(combined_df)}")
                print(f"{city_name}: {len(new_df_unique)} hotels")
                print(f"Other cities: {len(existing_df_other_cities)} hotels")
                
            except Exception as e:
                print(f"Error loading existing CSV: {e}")
                combined_df = new_df
        else:
            combined_df = new_df
            print("Creating new CSV file")
        
        # Save to CSV with proper column order
        combined_df = combined_df[column_order]
        combined_df.to_csv(csv_file, index=False, encoding='utf-8')
        print(f"Data saved to {csv_file}")
        print(f"Added {len(new_df)} new hotels for {hotels[0]['city']}")
        
    except Exception as e:
        print(f"\nError saving to CSV: {e}")
        import traceback
        traceback.print_exc()
        raise

def scrape_hotels(city_name, csv_file='all_hotels.csv'):
    """Main scraping function for a single city with enhanced data extraction"""
    driver = None
    try:
        print(f"\n{'='*60}")
        print(f"STARTING HOTEL SCRAPE FOR: {city_name.upper()}")
        print(f"{'='*60}")
        print(f"CSV file: {csv_file}")
        
        # Get next global index
        starting_index = get_next_global_index(csv_file)
        print(f"Starting global_index: {starting_index}")
        
        # Setup driver
        print("\nInitializing browser...")
        driver = setup_driver()
        print("Browser initialized")
        
        # Navigate to Booking.com
        print("\nNavigating to booking website...")
        driver.get(WEBSITE_URL)
        time.sleep(1.5)  # Reduced from 2
        print("Page loaded")
        
        # Handle popups
        print("\nHandling popups...")
        dismiss_popups(driver)
        
        # Search for city
        search_city(driver, city_name)
        time.sleep(1)  # Reduced from 2
        
        # Start search
        start_search(driver)
        time.sleep(2)  # Reduced from 3
        
        # Apply filters
        apply_filters(driver)
        
        # Scroll and load results
        scroll_and_load(driver, num_scrolls=3)
        
        # Extract data with enhanced fields
        results = extract_hotel_data(driver, city_name, starting_index)
        
        if results:
            # Save to CSV
            save_hotels_to_csv(results, csv_file)
            
            print(f"\n{'='*60}")
            print(f"SUCCESS: Scraped {len(results)} hotels for {city_name}")
            print(f"{'='*60}\n")
            return True
        else:
            print(f"\n{'='*60}")
            print(f"WARNING: No hotels found for {city_name}")
            print(f"{'='*60}\n")
            return False
            
    except Exception as e:
        print(f"\n{'='*60}")
        print(f"ERROR DURING SCRAPING")
        print(f"{'='*60}")
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False
        
    finally:
        if driver:
            driver.quit()
            print("\nBrowser closed")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scraper.py <city_name> [csv_file_path]")
        print("Example: python scraper.py Paris")
        print("Example: python scraper.py Paris C:/path/to/hotels.csv")
        sys.exit(1)
    
    city = sys.argv[1]
    csv_path = sys.argv[2] if len(sys.argv) > 2 else 'all_hotels.csv'
    
    print(f"City: {city}")
    print(f"CSV Path: {csv_path}")
    
    success = scrape_hotels(city, csv_path)
    
    sys.exit(0 if success else 1)
