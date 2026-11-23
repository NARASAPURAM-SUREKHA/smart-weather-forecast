from django.urls import path
from . import views

app_name = "weather"
urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("api/weather/", views.weather_api, name="weather_api"),
    path("api/cities/", views.city_suggestions, name="city_suggestions"),
    path("api/favorites/", views.favorite_list, name="favorite_list"),
    path("api/favorites/toggle/", views.toggle_favorite, name="toggle_favorite"),
]
