# Smart Weather Forecast — Project Documentation

## 1. Introduction

Smart Weather Forecast is a full-stack Django web application for searching and viewing weather information for cities worldwide. It combines a server-side weather integration with a responsive browser dashboard.

## 2. Objectives

- Present current weather information in a clear dashboard.
- Provide near-term forecast intervals and a five-day outlook.
- Support city search, suggestions and browser geolocation.
- Allow visitors to save favorite cities and revisit recent searches.
- Keep third-party API credentials out of frontend code.

## 3. System architecture

```text
Browser (HTML/CSS/JavaScript)
        |
        | HTTP / JSON + CSRF
        v
Django URL router
        |
        v
Weather views  ---------> SQLite models
        |
        v
Weather service module
        |
        | HTTPS requests (server-side API key)
        v
OpenWeatherMap API
```

## 4. Main modules

- `weatherproject/settings.py`: environment configuration, installed apps, middleware, SQLite and static files.
- `weather/urls.py`: routes for pages and JSON endpoints.
- `weather/views.py`: page rendering, input validation, JSON responses and session history.
- `weather/services.py`: OpenWeatherMap requests, response normalization, forecast aggregation and safe API errors.
- `weather/models.py`: session-scoped favorite cities and search history.
- `weather/forms.py`: city search input validation.
- `templates/`: shared layout, dashboard and about page.
- `static/css/style.css`: responsive dashboard styling and themes.
- `static/js/main.js`: search, autocomplete, geolocation, favorites, rendering and theme behavior.

## 5. Data model

### FavoriteCity
Stores a city name and country code against a Django session key. A uniqueness constraint prevents the same city being saved twice in one session.

### SearchHistory
Stores recently searched city names against a session key. The view retains a small recent-search window for each session.

## 6. Weather data flow

1. A visitor submits a city or chooses a suggested location.
2. The browser calls `/api/weather/` with a city name or coordinates.
3. Django validates input and calls `get_weather()`.
4. The service requests current conditions and the 5-day / 3-hour forecast.
5. The service converts units and normalizes the data.
6. Django returns JSON; JavaScript updates the dashboard.
7. For city searches, Django updates the session's recent-search record.

## 7. Error handling

The service maps common provider responses (invalid key, missing city, rate limit, server outage) and network failures to safe messages. The browser displays those messages in an alert area. No mock weather data is returned when the API is unavailable.

## 8. Security considerations

- API key and Django secret are loaded from `.env`.
- `.env` is excluded from version control.
- Weather requests run on the server.
- Favorite updates use Django CSRF protection.
- User-provided city names are length-checked and escaped before client-side rendering.
- Production deployment must set `DEBUG=False`, a strong secret, trusted hosts and HTTPS/security cookie settings.

## 9. Testing

Django tests cover homepage and about page rendering, mocked city search, invalid city responses, API failure handling, input length validation and favorite add/remove behavior. Tests do not require a live OpenWeatherMap key because external calls are mocked.

## 10. Known data constraints

The standard 5-day / 3-hour forecast endpoint does not provide a true hourly forecast. The application labels its upcoming intervals accurately and derives daily high/low values from the returned intervals. Weather availability and forecast granularity are controlled by the provider.
