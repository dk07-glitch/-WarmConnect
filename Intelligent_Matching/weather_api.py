
import requests


GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


def get_temperature(city="Vaniyambadi"):

    try:
        # Find city coordinates
        geo_response = requests.get(
            GEOCODING_URL,
            params={
                "name": city,
                "count": 5,
                "language": "en",
                "format": "json"
            },
            timeout=15
        )

        geo_response.raise_for_status()
        geo_data = geo_response.json()

        locations = geo_data.get("results", [])

        # Prefer a location in India
        location = next(
            (place for place in locations
             if place.get("country_code") == "IN"),
            locations[0] if locations else None
        )

        if not location:
            print("City not found:", city)
            return None

        latitude = location["latitude"]
        longitude = location["longitude"]

        # Get current weather
        weather_response = requests.get(
            WEATHER_URL,
            params={
                "latitude": latitude,
                "longitude": longitude,
                "current": "temperature_2m"
            },
            timeout=15
        )

        weather_response.raise_for_status()
        weather_data = weather_response.json()

        temperature = weather_data["current"]["temperature_2m"]

        return float(temperature)

    except requests.RequestException as error:
        print("Weather API error:", error)
        return None

    except (KeyError, TypeError, ValueError) as error:
        print("Weather data error:", error)
        return None


if __name__ == "__main__":

    city = "Vaniyambadi"

    temperature = get_temperature(city)

    if temperature is not None:
        print("\n--- LIVE WEATHER REPORT ---")
        print("Location:", city)
        print("Current Temperature:", temperature, "°C")
