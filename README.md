# Smart Weather Forecast Application

A responsive full-stack weather dashboard built with Python, Django, SQLite, Bootstrap 5 and the OpenWeatherMap API.

## Features

- Search for cities worldwide with geocoding suggestions.
- Current conditions: temperature, feels-like, description, humidity, pressure, wind, visibility, clouds, sunrise and sunset.
- Hourly outlook using the upcoming 3-hour forecast intervals.
- Five-day daily summary derived from OpenWeatherMap's 5-day / 3-hour forecast response.
- Browser geolocation (only after the user grants permission).
- Session-based favorite cities and recent searches.
- Responsive layout, light/dark theme, loading and error states.
- Server-side API key storage and request timeouts/error handling.

## Technology

- Python 3.10+
- Django 5.2
- SQLite
- requests and python-dotenv
- HTML, CSS, JavaScript, Bootstrap 5 and Bootstrap Icons

## Project structure

```text
smart_weather_forecast/
├── manage.py
├── requirements.txt
├── .env.example
├── README.md
├── weatherproject/       # Django settings and root URLs
├── weather/              # Weather API, models, views and tests
│   └── migrations/
├── templates/            # Django HTML templates
├── static/
│   ├── css/style.css
│   └── js/main.js
└── docs/
    ├── PROJECT_DOCUMENTATION.md
    └── API_SETUP.md
```

## Setup on Windows 10/11 with VS Code

### 1. Install prerequisites

Install Python 3.10 or newer and Visual Studio Code. During Python installation, enable **Add Python to PATH**.

Open the extracted project folder in VS Code. Open **Terminal → New Terminal** and select PowerShell.

### 2. Create and activate a virtual environment

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run this for the current terminal session and activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure OpenWeatherMap

1. Create an account at https://openweathermap.org/.
2. Generate an API key from your account.
3. Copy `.env.example` to a new file named `.env` in the project root.
4. Open `.env` and replace `your_openweathermap_api_key_here` with your key.
5. Replace the development `SECRET_KEY` with a long random value. Keep `.env` private; it is excluded by `.gitignore`.

Example `.env`:

```env
OPENWEATHERMAP_API_KEY=your_actual_key
SECRET_KEY=a-long-random-secret-value
DEBUG=True
ALLOWED_HOSTS=127.0.0.1,localhost
```

New OpenWeatherMap keys may take a little time to become active. The application does not fabricate weather data; without a valid key, the dashboard shows a configuration error.

### 5. Create the database

```powershell
python manage.py migrate
```

### 6. Run tests

```powershell
python manage.py test
```

### 7. Start the development server

```powershell
python manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser.

Stop the server with `Ctrl+C`.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/weather/?city=London` | Current weather and forecasts by city |
| GET | `/api/weather/?lat=17.385&lon=78.486` | Weather by coordinates |
| GET | `/api/cities/?q=Hyder` | City autocomplete suggestions |
| GET | `/api/favorites/` | List session favorites |
| POST | `/api/favorites/toggle/` | Add/remove a favorite (CSRF protected) |

## Troubleshooting

- **`python` is not recognized:** reinstall Python with PATH enabled, or use the Python launcher `py`.
- **Activation is disabled:** use the process-scoped PowerShell execution policy command above.
- **API key not configured:** confirm `.env` is in the same folder as `manage.py`, and that the variable is named `OPENWEATHERMAP_API_KEY`.
- **401 Unauthorized:** verify the key and wait for a newly generated key to activate.
- **404 city not found:** try a city name with its country, such as `Paris,FR`.
- **429 rate limit:** wait before retrying; avoid repeated rapid searches.
- **No geolocation:** allow location access in the browser. Geolocation generally requires localhost or HTTPS.
- **Port already in use:** run `python manage.py runserver 8001`.

## Architecture overview

The browser sends requests to Django JSON endpoints. `weather/views.py` validates the request and calls `weather/services.py`. The service contacts OpenWeatherMap from the server, normalizes its responses and returns a predictable data structure. The JavaScript renders the response without exposing the API key. SQLite stores favorites and recent searches by anonymous browser session.

## Limitations and notes

- The forecast endpoint used here provides 3-hour forecast steps for up to five days. The hourly strip therefore shows the next eight available 3-hour entries, not true hourly observations.
- Daily min/max values are aggregated from the available forecast steps; they are not guaranteed to represent the provider's official daily extremes.
- Favorites and search history are associated with the browser session, not a registered user account. Clearing browser cookies starts a new session.
- Bootstrap, Bootstrap Icons and Google Fonts are loaded from CDNs, so the interface needs internet access for those assets.
- This project is configured for local development. Review Django deployment security settings before production hosting.

## Future enhancements

User accounts and cross-device favorites, weather alerts, radar layers, charts, caching, background refresh, accessibility audits and deployment automation.
