from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import csv
import os
import time

"""============================================================================"""
"""The website url must be added and the css selector must be found by yourself"""
"""============================================================================"""

WEBSITE_URL =""

def dismiss_popups(driver):
    """Handle cookie and sign-in popups"""
    # Cookie popup
    try:
        cookie_button = WebDriverWait(driver, 3).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[id='cookie_popup']"))
        )
        cookie_button.click()
        print("Cookie popup dismissed")
        time.sleep(1)
    except:
        print("No cookie popup found or already dismissed")

    # Sign in popup
    try:
        close_button = WebDriverWait(driver, 3).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button[aria-label*='sign_in_popup']"))
        )
        close_button.click()
        print("Sign-in popup dismissed")
        time.sleep(1)
    except:
        print("No sign-in popup found")

def search_city(driver, city_name):
    """Enter city name and select from autocomplete"""
    print(f"Entering destination: {city_name}")
    search_box = WebDriverWait(driver, 10).until(
        EC.element_to_be_clickable((By.NAME, "ss"))
    )
    
    search_box.send_keys(Keys.CONTROL + "a")
    search_box.send_keys(Keys.DELETE)
    time.sleep(0.5)
    search_box.clear()
    search_box.send_keys(city_name)
    time.sleep(2)

    # Select first suggestion
    print(f"Selecting {city_name} from autocomplete...")
    first_suggestion = WebDriverWait(driver, 3).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "li[class='first_suggestion']"))
    )
    first_suggestion.click()
    print("Autocomplete suggestion clicked")
    time.sleep(2)

def start_search(driver):
    """Click search button"""
    print("Starting search...")
    search_button = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.CSS_SELECTOR, "button[type='search_button']"))
    )
    search_button.click()
    print("Search button clicked")

def apply_filters(driver):
    """Apply hotel and best rating filters"""
    print("Filtering by hotel")
    hotel_filter = driver.find_element(By.XPATH, "(//div[div[text()='Hotels']])[1]")
    hotel_filter.click()
    time.sleep(1)

    print("Filtering by best note")
    best_note = driver.find_element(By.XPATH, "//div[div[text()='Superb: 9+']]")
    best_note.click()
    time.sleep(1)
    
    result_filter = driver.find_element(By.CSS_SELECTOR, "h1[class='hotel_count']").text
    
    res = result_filter.split()[2]
    try:
        num = int(res)
    except ValueError:
        num = None
    
    if num is None or num < 20:
        best_note = driver.find_element(By.XPATH, "//div[div[text()='Superb: 9+']]")
        best_note.click()
        time.sleep(1)

    


def scroll_and_load(driver, num_scrolls=5):
    """Scroll to load more results"""
    print("Waiting for results...")
    WebDriverWait(driver, 15).until(
        EC.presence_of_element_located((By.CSS_SELECTOR, "div[data-testid='hotel_card']"))
    )
    time.sleep(2)

    print("Scrolling to load more hotels...")
    scroll_pause_time = 2
    previous_hotel_count = 0
    no_new_hotels_count = 0

    for scroll in range(num_scrolls):
        current_hotels = driver.find_elements(By.CSS_SELECTOR, "div[data-testid='hotel_card']")
        current_count = len(current_hotels)
        
        print(f"Scroll {scroll + 1}/{num_scrolls}: Currently {current_count} hotels loaded")
        
        if current_count == previous_hotel_count:
            no_new_hotels_count += 1
            print("No new hotels loaded")
            
            if no_new_hotels_count >= 2:
                print("Reached end of results")
                break
        else:
            no_new_hotels_count = 0
            previous_hotel_count = current_count
        
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(scroll_pause_time)

    print("Finished scrolling, extracting all hotels...")
    time.sleep(2)

def extract_hotel_data(driver, city_name, starting_index=1):
    """Extract hotel data from current page"""
    results = []
    hotels = driver.find_elements(By.CSS_SELECTOR, "div[data-testid='hotel_card']")

    for i, hotel in enumerate(hotels):
        try:
            nom_hotel = hotel.find_element(By.CSS_SELECTOR, "div[data-testid='hotel_name']").text
        except:
            nom_hotel = "N/A"
        
        try:
            note = hotel.find_element(By.CSS_SELECTOR, "div[class='rating']").text
        except:
            note = "N/A"
        
        try:
            nombre_note = hotel.find_element(By.CSS_SELECTOR, "div[class='number_rating']").text
        except:
            nombre_note = "N/A"
            
        try:
            link_element = hotel.find_element(By.CSS_SELECTOR, "a[class='hotel_link']")
            link = link_element.get_attribute("href")
        except:
            link = "N/A"
        
        # Get description
        recommended_units_text = []
        try:
            recommended_units = hotel.find_element(By.CSS_SELECTOR, "div[data-testid='description_card']")
            descendants = recommended_units.find_elements(By.XPATH, ".//*")
            
            for descendant in descendants:
                text = descendant.text.strip()
                if text and text not in recommended_units_text:
                    recommended_units_text.append(text)
        except:
            recommended_units_text = []
        
        results.append({
            "global_index": starting_index + i,
            "city": city_name,
            "nom_hotel": nom_hotel,
            "note": note,
            "nombre_avis": nombre_note,
            "recommended_units_text": "; ".join(recommended_units_text),
            "booking_url": link
        })
    
    return results

def save_to_csv(all_data, folder="data", filename="all_hotels.csv"):
    """Save all data to a specific folder"""
    if not all_data:
        print("No data to save")
        return
    
    # Ensure the folder exists, create it if it doesn't
    os.makedirs(folder, exist_ok=True)
    
    # Full path to the file
    file_path = os.path.join(folder, filename)
    
    fieldnames = ["global_index", "city", "nom_hotel", "note", 
                  "nombre_avis", "recommended_units_text", "booking_url"]
    
    with open(file_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(all_data)
    
    print(f"\nAll data saved to {file_path}")
    print(f"Total hotels: {len(all_data)}")

def scrape_city(driver, city_name, is_first_city=False, starting_index=1):
    """Scrape hotels for a single city"""
    print(f"\n{'='*60}")
    print(f"Starting scrape for: {city_name}")
    print(f"{'='*60}\n")
    
    if is_first_city:
        driver.get(WEBSITE_URL)
        time.sleep(2)
        dismiss_popups(driver)
    else:
        # Go back to home page for next search
        driver.get(WEBSITE_URL)
        time.sleep(2)
    
    search_city(driver, city_name)
    time.sleep(2)
    start_search(driver)
    time.sleep(2)
    apply_filters(driver)
    scroll_and_load(driver, num_scrolls=5)
    
    results = extract_hotel_data(driver, city_name, starting_index)
    print(f"\nFound {len(results)} hotels in {city_name}")
    
    return results

def main():
    # List of cities to scrape
    cities = ["Mont Saint Michel", "St Malo, France", "Bayeux", "Le Havre", "Rouen", "Paris", "Amiens", "Lille", "Strasbourg",
          "Chateau du Haut Koenigsbourg", "Colmar", "Eguisheim", "Besancon", "Dijon", "Annecy", "Grenoble",
          "Lyon", "Gorges du Verdon", "Bormes les Mimosas", "Cassis", "Marseille", "Aix en Provence", "Avignon",
          "Uzes", "Nimes", "Aigues Mortes", "Saintes Maries de la mer", "Collioure", "Carcassonne", "Ariege",
          "Toulouse", "Montauban", "Biarritz", "Bayonne", "La Rochelle"]
    
    # Initialize driver
    driver = webdriver.Chrome()
    
    try:
        all_results = []
        global_counter = 1
        
        for idx, city in enumerate(cities):
            try:
                results = scrape_city(driver, city, is_first_city=(idx == 0), starting_index=global_counter)
                all_results.extend(results)
                global_counter += len(results)
                
                # Wait between cities
                if idx < len(cities) - 1:
                    print(f"\nWaiting before next city...")
                    time.sleep(3)
                    
            except Exception as e:
                print(f"Error scraping {city}: {str(e)}")
                continue
        
        # Save all results to single CSV
        save_to_csv(all_results)
        
        # Print summary
        print(f"\n{'='*60}")
        print("SCRAPING SUMMARY")
        print(f"{'='*60}")
        
        # Count hotels per city
        city_counts = {}
        for result in all_results:
            city = result['city']
            city_counts[city] = city_counts.get(city, 0) + 1
        
        for city, count in city_counts.items():
            print(f"{city}: {count} hotels")
        
        print(f"\nTotal hotels scraped: {len(all_results)}")
        print(f"{'='*60}\n")
        
    finally:
        driver.quit()

if __name__ == "__main__":
    main()