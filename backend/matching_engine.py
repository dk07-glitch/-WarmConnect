"""Cloud adaptation of the team's Intelligent_Matching scoring and allocation.

Input is live DynamoDB records, not local JSON. This calculates a recommendation
for one selected donation; it does not reserve or change inventory.
"""
import json
import math
import time
from urllib.parse import urlencode
from urllib.request import Request, urlopen

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"
WEATHER_CACHE = {}
URGENCY_ORDER = {"Critical": 4, "High": 3, "Medium": 2, "Low": 1}


def city_key(city):
    return " ".join(str(city).casefold().split())


def fetch_json(url, params):
    request = Request(url + "?" + urlencode(params),
                      headers={"User-Agent": "WarmConnect-Hackathon/1.0",
                               "Accept": "application/json"})
    with urlopen(request, timeout=3) as response:
        return json.loads(response.read(200_000))


def get_city_weather(city):
    """Send only the city name to Open-Meteo; never donor/NGO names or PINs."""
    key = city_key(city)
    cached = WEATHER_CACHE.get(key)
    now = time.monotonic()
    if cached and now - cached[0] < 300:
        return cached[1]
    result = {"source": "Open-Meteo", "status": "unavailable",
              "temperature": None, "observedAt": None}
    try:
        geo = fetch_json(GEOCODING_URL, {"name": city, "count": 10, "language": "en",
                                         "format": "json", "countryCode": "IN"})
        locations = geo.get("results", [])
        location = next((x for x in locations if x.get("country_code") == "IN"
                         and city_key(x.get("name", "")) == key), None)
        if location:
            weather = fetch_json(WEATHER_URL, {
                "latitude": location["latitude"], "longitude": location["longitude"],
                "current": "temperature_2m", "temperature_unit": "celsius", "timezone": "UTC"})
            current = weather["current"]
            temp = float(current["temperature_2m"])
            observed_at = current["time"]
            if math.isfinite(temp) and -80 <= temp <= 65 and isinstance(observed_at, str):
                result = {"source": "Open-Meteo", "status": "available",
                          "temperature": temp, "observedAt": observed_at}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        # A provider outage does not prevent matching. Do not fabricate weather.
        pass
    if len(WEATHER_CACHE) >= 32:
        WEATHER_CACHE.pop(next(iter(WEATHER_CACHE)))
    WEATHER_CACHE[key] = (now, result)
    return result


def priority_components(urgency, temperature, shortage):
    # Based on teammate's 50/30/20 scoring. Critical now has explicit support.
    urgency_points = {"Critical": 50, "High": 45, "Medium": 30, "Low": 10}[urgency]
    weather_points = (0 if temperature is None else
                      30 if temperature <= 10 else 20 if temperature <= 18
                      else 10 if temperature <= 25 else 0)
    shortage_points = 20 if shortage >= 30 else 10 if shortage >= 15 else 5
    return {"urgency": urgency_points, "weather": weather_points, "shortage": shortage_points}


def recommend(donation, requests, weather_lookup=get_city_weather):
    eligible = []
    for request in requests:
        if (request.get("status") != "Pending"
            or request.get("urgency") not in URGENCY_ORDER
            or city_key(request.get("city")) != city_key(donation["city"])
            or request.get("item") != donation["item"]):
            continue
        shortage = max(0, int(request["requiredQuantity"]) - int(request["availableStock"]))
        if shortage:
            eligible.append((request, shortage))

    weather = (weather_lookup(donation["city"]) if eligible else
               {"source": "Open-Meteo", "status": "not_needed",
                "temperature": None, "observedAt": None})
    candidates = []
    for request, shortage in eligible:
        components = priority_components(request["urgency"], weather["temperature"], shortage)
        candidates.append((request, shortage, components, sum(components.values())))
    candidates.sort(key=lambda x: (-x[3], -URGENCY_ORDER[x[0]["urgency"]],
                                   -x[1], x[0].get("createdAt", ""), x[0]["id"]))

    available = int(donation["quantity"])
    matches = []
    for request, shortage, components, score in candidates:
        if available <= 0:
            break
        quantity = min(available, shortage)
        available -= quantity
        weather_reason = (f'{weather["temperature"]:g}°C (+{components["weather"]})'
                          if weather["temperature"] is not None
                          else "Weather unavailable (+0; no simulated temperature)")
        matches.append({
            "id": f'{donation["id"]}:{request["id"]}', "requestId": request["id"],
            **{k: request[k] for k in ("organization", "organizationType", "city",
                                     "pincode", "item", "urgency", "beneficiaries",
                                     "requiredQuantity", "availableStock")},
            "shortage": shortage, "temperature": weather["temperature"], "distance": None,
            "priorityScore": score, "scoreComponents": components,
            "recommendedQuantity": quantity, "status": "Recommended",
            "reason": (f'Same city and item. {request["urgency"]} urgency '
                       f'(+{components["urgency"]}); {shortage} unmet items '
                       f'(+{components["shortage"]}); {weather_reason}.'),
        })
    return {
        "isDemo": False, "source": "AWS DynamoDB", "weather": weather,
        "donation": {k: donation[k] for k in ("id", "name", "city", "pincode", "item", "quantity")},
        "matches": matches, "eligibleRequests": len(eligible),
        "eligibleShortage": sum(shortage for _, shortage in eligible),
        "eligibleCriticalRequests": sum(request["urgency"] == "Critical" for request, _ in eligible),
        "recommendationOnly": True,
    }
