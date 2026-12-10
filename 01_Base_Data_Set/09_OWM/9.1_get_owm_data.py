import psycopg2
import requests
from datetime import datetime, timezone
import time

# Add parent directory to sys.path
import sys
from pathlib import Path

# path to the current .py file
here = Path(__file__).resolve()
# parent folder of the script
parent = here.parent
# if you want the parent of the parent
grandparent = here.parent.parent.parent
# add to sys.path
sys.path.insert(0, str(grandparent))
import postgres

SQLConnector = postgres.Connector()
from sqlalchemy import text
from tqdm import tqdm

# Configuration variables (replace with your actual values)
DB_HOST = "*****"
DB_NAME = "*****"
DB_USER = "*****"
DB_PASSWORD = "*****"

OPENWEATHER_API_KEY = "*****"
# OWM API Documentation: https://openweathermap.org/history


def get_database_connection():
    """Create and return a connection to the PostgreSQL database."""
    conn = psycopg2.connect(
        host=DB_HOST, database=DB_NAME, user=DB_USER, password=DB_PASSWORD
    )
    return conn


def fetch_source_locations(conn):
    """Query the source table and return all rows with location data."""
    cur = conn.cursor()
    cur.execute(
        "SELECT id, latitude, longitude, timestamp_yyyy_mm_dd_hh_mm FROM volvo_connect_ors_owm ORDER BY id;"
    )
    rows = cur.fetchall()
    cur.close()
    return rows


def get_weather_data(lat, lon, timestamp):
    """Call the OpenWeatherMap API for a given latitude and longitude."""
    # Construct the URL with the given lat, lon, and API key.
    cnt = 1
    start = timestamp
    # start = datetime.strptime(start, '%Y-%m-%d %H:%M:%S')
    start = start.replace(tzinfo=timezone.utc).timestamp()
    url = f"https://history.openweathermap.org/data/2.5/history/city?lat={lat}&lon={lon}&type=hour&start={start}&cnt={cnt}&appid={OPENWEATHER_API_KEY}"
    response = requests.get(url)
    if response.status_code == 200:
        # Parse and return JSON data
        response = response.json()
        return response
    else:
        print(
            f"Error calling API for lat:{lat}, lon:{lon}, time:{timestamp}, status: {response.status_code}"
        )
        return None


def main():
    # Connect to the PostgreSQL database.
    conn = get_database_connection()

    try:
        # Retrieve all rows from the source table.
        locations = fetch_source_locations(conn)
        # print(f"Processing {len(locations)} rows.")
        # print(locations)

        for row in tqdm(locations):
            time.sleep(0.1)
            source_id, lat, lon, timestamp = row
            # Get weather data for the given location
            weather_json = get_weather_data(lat, lon, timestamp)
            if weather_json:
                # Extract weather data. Adjust the keys based on the API response structure.
                # Here we extract "weather_main" (like 'Clear', 'Clouds') and "temperature" in Celsius.

                updates = []
                data = weather_json

                updates.append(
                    {
                        "id": source_id,
                        "temp": data["list"][0]["main"].get("temp"),
                        "pressure": data["list"][0]["main"].get("pressure"),
                        "humidity": data["list"][0]["main"].get("humidity"),
                        "wind_speed": data["list"][0].get("wind").get("speed"),
                        "wind_angle": data["list"][0].get("wind").get("deg"),
                        "wind_gust": data["list"][0].get("wind").get("gust"),
                        "cloudiness": data["list"][0].get("clouds").get("all"),
                        "weather_main": data["list"][0].get("weather")[0].get("main"),
                        "rain_last_hour": data["list"][0].get("rain", {}).get("1h"),
                    }
                )

                # Once per trip_id, in a single transaction:
            sql = text("""
                    UPDATE volvo_connect_ors_owm
                    SET
                    ambient_temp = :temp,
                    wind_speed = :wind_speed,
                    wind_angle = :wind_angle,
                    wind_gust = :wind_gust,
                    humidity = :humidity,
                    pressure = :pressure,
                    cloudiness = :cloudiness,
                    condition_ = :weather_main,
                    rain_last_hour_mm =:rain_last_hour
                    WHERE id = :id
                    """)

            with SQLConnector.engine.begin() as conn:
                if updates:
                    conn.execute(sql, updates)  # updates = list of dicts

    except Exception as e:
        print("An error occurred:", e)
    finally:
        conn.close()


if __name__ == "__main__":
    main()
