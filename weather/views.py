import json
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.http import require_GET, require_POST
from django.views.decorators.csrf import ensure_csrf_cookie
from .forms import CitySearchForm
from .models import FavoriteCity, SearchHistory
from .services import get_weather, search_cities, WeatherServiceError


def _session_key(request):
    if not request.session.session_key:
        request.session.create()
    return request.session.session_key


@ensure_csrf_cookie
def home(request):
    favorites = FavoriteCity.objects.filter(session_key=_session_key(request))
    recent = SearchHistory.objects.filter(session_key=request.session.session_key)[:6]
    return render(request, "home.html", {
        "form": CitySearchForm(),
        "favorites": favorites,
        "recent": recent,
    })


def about(request):
    return render(request, "about.html")


@require_GET
def weather_api(request):
    city = request.GET.get("city", "").strip()
    lat, lon = request.GET.get("lat"), request.GET.get("lon")
    if city and len(city) > 120:
        return JsonResponse({"error": "City name is too long."}, status=400)
    try:
        data = get_weather(city=city or None, lat=lat, lon=lon)
        current = data["current"]
        if city:
            key = _session_key(request)
            SearchHistory.objects.update_or_create(
                session_key=key, city_name=current["city"],
                defaults={"country_code": current["country"]},
            )
            old_ids = list(
                SearchHistory.objects.filter(session_key=key)
                .order_by("-searched_at").values_list("id", flat=True)[8:]
            )
            if old_ids:
                SearchHistory.objects.filter(id__in=old_ids).delete()
        return JsonResponse(data)
    except WeatherServiceError as exc:
        return JsonResponse({"error": str(exc)}, status=400)


@require_GET
def city_suggestions(request):
    query = request.GET.get("q", "").strip()
    if len(query) < 2:
        return JsonResponse({"results": []})
    try:
        return JsonResponse({"results": search_cities(query)})
    except WeatherServiceError as exc:
        return JsonResponse({"error": str(exc)}, status=400)


@require_POST
def toggle_favorite(request):
    try:
        payload = json.loads(request.body or "{}")
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid request body."}, status=400)
    city = str(payload.get("city", "")).strip()
    country = str(payload.get("country", "")).strip()[:3]
    if not city or len(city) > 120:
        return JsonResponse({"error": "A valid city is required."}, status=400)
    key = _session_key(request)
    favorite = FavoriteCity.objects.filter(session_key=key, city_name__iexact=city).first()
    if favorite:
        favorite.delete()
        return JsonResponse({"favorite": False, "message": "Removed from favorites."})
    FavoriteCity.objects.create(session_key=key, city_name=city, country_code=country)
    return JsonResponse({"favorite": True, "message": "Added to favorites."})


@require_GET
def favorite_list(request):
    key = _session_key(request)
    return JsonResponse({"favorites": [
        {"city": item.city_name, "country": item.country_code}
        for item in FavoriteCity.objects.filter(session_key=key)
    ]})
