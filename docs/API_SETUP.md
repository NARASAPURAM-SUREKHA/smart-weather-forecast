# OpenWeatherMap API Setup

1. Register at https://openweathermap.org/.
2. Open your account's API keys page and create/copy a key.
3. In the project root, copy `.env.example` to `.env`.
4. Set `OPENWEATHERMAP_API_KEY` to the key value.
5. Restart Django after changing `.env`.

The application uses:
- Current Weather endpoint: `/data/2.5/weather`
- 5 Day / 3 Hour Forecast endpoint: `/data/2.5/forecast`
- Geocoding direct endpoint: `/geo/1.0/direct`

Requests are sent by the Django backend using HTTPS and a timeout. The API key is never sent to browser JavaScript. Provider plan limits and activation times apply. Check the OpenWeatherMap documentation and your account's subscription for current access conditions.
