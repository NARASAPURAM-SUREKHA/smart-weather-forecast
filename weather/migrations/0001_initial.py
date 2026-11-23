from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="FavoriteCity",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("session_key", models.CharField(db_index=True, max_length=40)),
                ("city_name", models.CharField(max_length=120)),
                ("country_code", models.CharField(blank=True, max_length=3)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
            ],
            options={"ordering": ["city_name"]},
        ),
        migrations.CreateModel(
            name="SearchHistory",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("session_key", models.CharField(db_index=True, max_length=40)),
                ("city_name", models.CharField(max_length=120)),
                ("country_code", models.CharField(blank=True, max_length=3)),
                ("searched_at", models.DateTimeField(auto_now=True)),
            ],
            options={"ordering": ["-searched_at"]},
        ),
        migrations.AddConstraint(
            model_name="favoritecity",
            constraint=models.UniqueConstraint(fields=("session_key", "city_name"), name="unique_favorite_per_session"),
        ),
    ]
