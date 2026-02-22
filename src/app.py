import streamlit as st
import pandas as pd
import requests
import subprocess
import os
from datetime import datetime
import sys

# Page configuration
st.set_page_config(
    page_title="Hotel Finder & Weather",
    page_icon="🏨",
    layout="wide"
)

# Title
st.title("🏨 Hotel Finder with Live Weather")
st.markdown("---")

# Get the current directory
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
SCRAPER_FILE = os.path.join(CURRENT_DIR, 'active_scraper_app.py')
DATA_DIR = r'c:\Users\souri\Desktop\Kayak\1rst_Kayak\Data'
CSV_FILE = os.path.join(DATA_DIR, 'all_hotels.csv')


# Load hotel data - FIXED: Added ttl parameter and removed force_reload
@st.cache_data(ttl=10)  # Cache for only 10 seconds to ensure fresh data
def load_hotel_data():
    """Load hotel data from CSV"""
    if os.path.exists(CSV_FILE):
        df = pd.read_csv(CSV_FILE)
        return df
    return pd.DataFrame()


# Get city coordinates using OpenStreetMap Nominatim API
def get_city_coordinates(city_name):
    """Get latitude and longitude for a city"""
    try:
        url = "https://nominatim.openstreetmap.org/search"
        params = {
            'q': city_name,
            'format': 'json',
            'limit': 1
        }
        headers = {
            'User-Agent': 'HotelFinderApp/1.0'
        }
        
        response = requests.get(url, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        if data:
            return float(data[0]['lat']), float(data[0]['lon']), data[0]['display_name']
        return None, None, None
    except Exception as e:
        st.error(f"Error getting coordinates: {e}")
        return None, None, None

# Get weather data
def get_weather(lat, lon):
    """Fetch current weather data using Open-Meteo API (free, no API key needed)"""
    try:
        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            'latitude': lat,
            'longitude': lon,
            'current': 'temperature_2m,relative_humidity_2m,precipitation,weather_code,wind_speed_10m',
            'timezone': 'auto'
        }
        
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        
        return response.json()
    except Exception as e:
        st.error(f"Error fetching weather: {e}")
        return None

# Weather code descriptions
WEATHER_CODES = {
    0: "☀️ Clear sky",
    1: "🌤️ Mainly clear",
    2: "⛅ Partly cloudy",
    3: "☁️ Overcast",
    45: "🌫️ Foggy",
    48: "🌫️ Depositing rime fog",
    51: "🌦️ Light drizzle",
    53: "🌦️ Moderate drizzle",
    55: "🌧️ Dense drizzle",
    61: "🌧️ Slight rain",
    63: "🌧️ Moderate rain",
    65: "🌧️ Heavy rain",
    71: "❄️ Slight snow",
    73: "❄️ Moderate snow",
    75: "❄️ Heavy snow",
    77: "❄️ Snow grains",
    80: "🌦️ Slight rain showers",
    81: "🌧️ Moderate rain showers",
    82: "⛈️ Violent rain showers",
    85: "🌨️ Slight snow showers",
    86: "🌨️ Heavy snow showers",
    95: "⛈️ Thunderstorm",
    96: "⛈️ Thunderstorm with slight hail",
    99: "⛈️ Thunderstorm with heavy hail"
}

# Display weather information
def display_weather(weather_data, city_display_name):
    """Display weather information in a nice format"""
    if not weather_data:
        return
    
    current = weather_data.get('current', {})
    
    st.subheader(f"🌡️ Current Weather in {city_display_name}")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        temp = current.get('temperature_2m', 'N/A')
        st.metric("Temperature", f"{temp}°C")
    
    with col2:
        humidity = current.get('relative_humidity_2m', 'N/A')
        st.metric("Humidity", f"{humidity}%")
    
    with col3:
        wind = current.get('wind_speed_10m', 'N/A')
        st.metric("Wind Speed", f"{wind} km/h")
    
    with col4:
        precip = current.get('precipitation', 'N/A')
        st.metric("Precipitation", f"{precip} mm")
    
    weather_code = current.get('weather_code', 0)
    weather_desc = WEATHER_CODES.get(weather_code, "Unknown")
    st.info(f"**Conditions:** {weather_desc}")
    
    st.caption(f"Last updated: {current.get('time', 'N/A')}")

# Run scraper
def run_scraper(city_name):
    """Launch the scraper to get hotel data for a new city"""
    try:
        # Check if scraper file exists
        if not os.path.exists(SCRAPER_FILE):
            st.error(f"❌ Scraper file not found at: {SCRAPER_FILE}")
            return False
        
        st.info(f"🔍 Scraping hotel data for {city_name}... This may take 1-2 minutes.")
        
        # Create a progress placeholder
        progress_placeholder = st.empty()
        output_placeholder = st.empty()
        
        # Run the scraper script - let it handle paths internally
        process = subprocess.Popen(
            [sys.executable, SCRAPER_FILE, city_name, CSV_FILE],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            universal_newlines=True
        )
        
        # Show live output
        output_lines = []
        try:
            for line in iter(process.stdout.readline, ''):
                if line:
                    output_lines.append(line.strip())
                    output_placeholder.code("\n".join(output_lines[-20:]))

            # Wait for process to complete
            process.wait()
            
            if process.returncode == 0:
                st.success("✅ Scraping completed successfully!")
                # FIXED: Clear the cache to force reload
                load_hotel_data.clear()
                return True
            else:
                st.error(f"❌ Scraper exited with error code {process.returncode}")
                return False
                
        except Exception as e:
            process.kill()
            st.error(f"❌ Error during scraping: {e}")
            return False
            
    except FileNotFoundError:
        st.error(f"❌ Python interpreter or scraper file not found.")
        st.info(f"Looking for scraper at: {SCRAPER_FILE}")
        return False
    except Exception as e:
        st.error(f"❌ Error running scraper: {e}")
        import traceback
        st.code(traceback.format_exc())
        return False

# Main app logic
def main():
    # Load hotel data
    df = load_hotel_data()
    
    # Show file location info in sidebar
    with st.sidebar:
        st.subheader("📁 File Locations")
        st.caption(f"CSV File: {CSV_FILE}")
        st.caption(f"Scraper: {SCRAPER_FILE}")
        st.caption(f"CSV Exists: {'✅' if os.path.exists(CSV_FILE) else '❌'}")
        st.caption(f"Scraper Exists: {'✅' if os.path.exists(SCRAPER_FILE) else '❌'}")
        
        if df.empty:
            st.warning("No hotel data loaded")
        else:
            st.success(f"{len(df)} hotels in database")
            
            # FIXED: Show breakdown by city
            if 'city' in df.columns:
                st.markdown("**Hotels by City:**")
                city_counts = df['city'].value_counts()
                for city, count in city_counts.items():
                    st.caption(f"• {city}: {count} hotels")
    
    if df.empty:
        st.warning("⚠️ No hotel data available yet. Search for a city to start scraping!")
        # Don't return - allow user to search and scrape
    
    # Get unique cities from dataset
    available_cities = []
    if not df.empty:
        if 'city' in df.columns:
            available_cities = sorted(df['city'].unique().tolist())
        elif 'City' in df.columns:
            available_cities = sorted(df['City'].unique().tolist())
            df.rename(columns={'City': 'city'}, inplace=True)
    
    # City selection
    col1, col2 = st.columns([3, 1])
    
    with col1:
        city_input = st.text_input(
        "🏙️ Enter a city name:",
        placeholder="e.g., Paris, New York, Tokyo...",
        key="city_input"
    )

    
    with col2:
        st.write("")
        st.write("")
        search_button = st.button("🔍 Search", type="primary", use_container_width=True)
    
    # Show available cities if any
    if available_cities:
        with st.expander("📋 Cities available in database"):
            st.write(", ".join(available_cities))
    
    if search_button and city_input:
        st.session_state["selected_city"] = city_input.strip()

    if "selected_city" in st.session_state:
        city_input = st.session_state["selected_city"]

        # Get coordinates and weather
        lat, lon, city_display_name = get_city_coordinates(city_input)
        
        if lat and lon:
            weather_data = get_weather(lat, lon)
            display_weather(weather_data, city_display_name if city_display_name else city_input)
            
            st.markdown("---")
            
            # Check if city exists in dataset
            city_hotels = pd.DataFrame()
            if not df.empty:
                city_hotels = df[df['city'].str.lower() == city_input.lower()]
            
            if not city_hotels.empty:
                st.subheader(f"🏨 Hotels in {city_input}")
                st.write(f"Found **{len(city_hotels)}** hotels")
                
                # Display hotels
                st.dataframe(
                    city_hotels,
                    use_container_width=True,
                    hide_index=True
                )
                
                # Download option
                csv = city_hotels.to_csv(index=False)
                st.download_button(
                    label="📥 Download Results as CSV",
                    data=csv,
                    file_name=f"hotels_{city_input.lower().replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.csv",
                    mime="text/csv"
                )
            else:
                st.warning(f"⚠️ No hotels found for '{city_input}' in the database.")
                
                # Offer to scrape
                st.write("Would you like to search for hotels online?")
                
                col1, col2 = st.columns([1, 3])
                with col1:
                    if st.button("🌐 Scrape Hotels", type="secondary"):
                        if run_scraper(city_input):
                            st.info("🔄 Reloading data...")
                            # FIXED: Just rerun, cache is already cleared
                            st.rerun()


        else:
            st.error(f"❌ Could not find location for '{city_input}'. Please check the spelling.")
    
    # Footer
    st.markdown("---")
    st.caption("Data sources: OpenStreetMap Nominatim API (geocoding) | Open-Meteo API (weather)")

if __name__ == "__main__":
    main()
