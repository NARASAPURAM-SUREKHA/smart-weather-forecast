from django import forms

class CitySearchForm(forms.Form):
    city = forms.CharField(
        max_length=120,
        strip=True,
        widget=forms.TextInput(attrs={
            "class": "form-control search-input",
            "placeholder": "Search any city…",
            "autocomplete": "off",
            "aria-label": "City name",
        }),
    )

    def clean_city(self):
        city = self.cleaned_data["city"]
        if len(city) < 2:
            raise forms.ValidationError("Enter at least two characters.")
        return city
