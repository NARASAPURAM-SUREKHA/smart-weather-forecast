from datetime import datetime, timezone
from collections import defaultdict
import requests
from django.conf import settings


class WeatherServiceError(Exception):
    """A safe, user-facing weather service error."""


def _request(url, params):
    if not settings.OPENWEATHERMAP_API_KEY:
        raise WeatherServiceError(
            "Weather API key is not configured. Add your OpenWeatherMap key to the .env file."
        )
    params = {**params, "appid": settings.OPENWEATHERMAP_API_KEY}
    try:
        response = requests.get(url, params=params, timeout=settings.WEATHER_API_TIMEOUT)
    except requests.Timeout:
        raise WeatherServiceError("The weather service took too long to respond. Please try again.")
    except requests.RequestException:
        raise WeatherServiceError("Unable to reach the weather service. Check your internet connection.")
    if response.status_code == 401:
        raise WeatherServiceError("The API key was rejected. Check that your OpenWeatherMap key is active.")
    if response.status_code == 404:
        raise WeatherServiceError("We couldn't find that city. Check the spelling and try again.")
    if response.status_code == 429:
        raise WeatherServiceError("The weather service rate limit was reached. Please wait and try again.")
    if response.status_code >= 500:
        raise WeatherServiceError("The weather service is temporarily unavailable. Please try again later.")
    if not response.ok:
        raise WeatherServiceError("The weather service returned an unexpected response.")
    try:
        return response.json()
    except ValueError:
        raise WeatherServiceError("The weather service returned unreadable data.")


def _weather_icon(code):
    return f"https://openweathermap.org/img/wn/{code}@2x.png"


def _wind_direction(degrees):
    directions = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]
    return directions[round((degrees or 0) / 45) % 8]


def _format_time(timestamp, offset=0, fmt="%I:%M %p"):
    return datetime.fromtimestamp(timestamp + offset, tz=timezone.utc).strftime(fmt).lstrip("0")


def get_weather(city=None, lat=None, lon=None):
    if city:
        location = {"q": city}
    elif lat is not None and lon is not None:
        try:
            location = {"lat": float(lat), "lon": float(lon)}
        except (TypeError, ValueError):
            raise WeatherServiceError("The supplied location coordinates are invalid.")
    else:
        raise WeatherServiceError("Search for a city or allow access to your current location.")

    current = _request(f"{settings.OPENWEATHERMAP_BASE_URL}/weather", {
        **location, "units": "metric"
    })
    forecast = _request(f"{settings.OPENWEATHERMAP_BASE_URL}/forecast", {
        **location, "units": "metric"
    })

    offset = int(current.get("timezone", 0))
    weather = current.get("weather", [{}])[0]
    main = current.get("main", {})
    wind = current.get("wind", {})
    sys_data = current.get("sys", {})
    coord = current.get("coord", {})

    current_data = {
        "city": current.get("name", city or "Current location"),
        "country": sys_data.get("country", ""),
        "temperature": round(main.get("temp", 0)),
        "feels_like": round(main.get("feels_like", 0)),
        "condition": weather.get("main", "Unknown"),
        "description": weather.get("description", "").capitalize(),
        "icon": _weather_icon(weather.get("icon", "01d")),
        "humidity": main.get("humidity", 0),
        "pressure": main.get("pressure", 0),
        "wind_speed": round(wind.get("speed", 0) * 3.6, 1),
        "wind_direction": _wind_direction(wind.get("deg", 0)),
        "visibility": round(current.get("visibility", 0) / 1000, 1),
        "clouds": current.get("clouds", {}).get("all", 0),
        "sunrise": _format_time(sys_data.get("sunrise", 0), offset),
        "sunset": _format_time(sys_data.get("sunset", 0), offset),
        "updated": _format_time(current.get("dt", 0), offset),
        "latitude": coord.get("lat"),
        "longitude": coord.get("lon"),
    }

    entries = forecast.get("list", [])
    hourly = []
    daily = defaultdict(list)
    for item in entries:
        dt = item.get("dt", 0)
        local_dt = datetime.fromtimestamp(dt + offset, tz=timezone.utc)
        item_weather = item.get("weather", [{}])[0]
        item_main = item.get("main", {})
        hourly.append({
            "time": _format_time(dt, offset),
            "date": local_dt.strftime("%a, %b %d"),
            "temperature": round(item_main.get("temp", 0)),
            "icon": _weather_icon(item_weather.get("icon", "01d")),
            "condition": item_weather.get("main", ""),
            "humidity": item_main.get("humidity", 0),
            "wind_speed": round(item.get("wind", {}).get("speed", 0) * 3.6, 1),
        })
        daily[local_dt.date()].append(item)

    today = datetime.fromtimestamp(current.get("dt", 0) + offset, tz=timezone.utc).date()
    daily_forecast = []
    for day, items in sorted(daily.items()):
        if day == today:
            continue
        temps = [entry.get("main", {}).get("temp", 0) for entry in items]
        midday = min(items, key=lambda x: abs(datetime.fromtimestamp(x["dt"] + offset, tz=timezone.utc).hour - 12))
        day_weather = midday.get("weather", [{}])[0]
        daily_forecast.append({
            "day": day.strftime("%A"),
            "date": day.strftime("%b %d"),
            "min": round(min(temps)),
            "max": round(max(temps)),
            "icon": _weather_icon(day_weather.get("icon", "01d")),
            "condition": day_weather.get("main", "Unknown"),
            "humidity": round(sum(x.get("main", {}).get("humidity", 0) for x in items) / len(items)),
            "wind_speed": round(sum(x.get("wind", {}).get("speed", 0) for x in items) / len(items) * 3.6, 1),
        })

    return {
        "current": current_data,
        "hourly": hourly[:8],
        "daily": daily_forecast[:5],
    }


def search_cities(query):
    data = _request(f"{settings.OPENWEATHERMAP_GEO_URL}/direct", {"q": query, "limit": 5})
    return [{
        "name": item.get("name", ""),
        "state": item.get("state", ""),
        "country": item.get("country", ""),
        "label": ", ".join(part for part in [item.get("name"), item.get("state"), item.get("country")] if part),
        "lat": item.get("lat"),
        "lon": item.get("lon"),
    } for item in data]
