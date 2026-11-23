from unittest.mock import patch
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from .models import FavoriteCity
from .services import WeatherServiceError, get_weather


class WeatherPageTests(TestCase):
    def test_homepage_loads(self):
        response = self.client.get(reverse("weather:home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Smart Weather")

    def test_about_page_loads(self):
        self.assertEqual(self.client.get(reverse("weather:about")).status_code, 200)


class WeatherApiTests(TestCase):
    @patch("weather.views.get_weather")
    def test_city_search_returns_weather(self, mocked):
        mocked.return_value = {"current": {"city": "London", "country": "GB"}, "hourly": [], "daily": []}
        response = self.client.get(reverse("weather:weather_api"), {"city": "London"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["current"]["city"], "London")

    @patch("weather.views.get_weather")
    def test_invalid_city_error(self, mocked):
        mocked.side_effect = WeatherServiceError("We couldn't find that city.")
        response = self.client.get(reverse("weather:weather_api"), {"city": "NoSuchPlace"})
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.json())

    @patch("weather.views.get_weather")
    def test_api_failure_is_handled(self, mocked):
        mocked.side_effect = WeatherServiceError("Weather service unavailable.")
        response = self.client.get(reverse("weather:weather_api"), {"city": "Paris"})
        self.assertEqual(response.status_code, 400)

    def test_city_name_length_validation(self):
        response = self.client.get(reverse("weather:weather_api"), {"city": "x" * 121})
        self.assertEqual(response.status_code, 400)


class FavoriteTests(TestCase):
    def test_favorite_can_be_added_and_removed(self):
        self.client.get(reverse("weather:home"))
        response = self.client.post(
            reverse("weather:toggle_favorite"),
            data='{"city":"Hyderabad","country":"IN"}',
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()["favorite"])
        self.assertEqual(FavoriteCity.objects.count(), 1)

        response = self.client.post(
            reverse("weather:toggle_favorite"),
            data='{"city":"Hyderabad","country":"IN"}',
            content_type="application/json",
        )
        self.assertFalse(response.json()["favorite"])
        self.assertEqual(FavoriteCity.objects.count(), 0)
