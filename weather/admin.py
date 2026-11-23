from django.contrib import admin
from .models import FavoriteCity, SearchHistory

@admin.register(FavoriteCity)
class FavoriteCityAdmin(admin.ModelAdmin):
    list_display = ("city_name", "country_code", "session_key", "created_at")
    search_fields = ("city_name", "session_key")

@admin.register(SearchHistory)
class SearchHistoryAdmin(admin.ModelAdmin):
    list_display = ("city_name", "country_code", "session_key", "searched_at")
    search_fields = ("city_name", "session_key")
