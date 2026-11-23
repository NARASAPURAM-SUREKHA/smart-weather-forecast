from django.db import models

class FavoriteCity(models.Model):
    session_key = models.CharField(max_length=40, db_index=True)
    city_name = models.CharField(max_length=120)
    country_code = models.CharField(max_length=3, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["city_name"]
        constraints = [
            models.UniqueConstraint(fields=["session_key", "city_name"], name="unique_favorite_per_session")
        ]

    def __str__(self):
        return f"{self.city_name} ({self.country_code})".strip()


class SearchHistory(models.Model):
    session_key = models.CharField(max_length=40, db_index=True)
    city_name = models.CharField(max_length=120)
    country_code = models.CharField(max_length=3, blank=True)
    searched_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-searched_at"]

    def __str__(self):
        return self.city_name
