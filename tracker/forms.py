from django import forms

from .models import WatchedArea


class WatchedAreaForm(forms.ModelForm):
    # We redeclare these fields so we can add min/max limits.
    latitude = forms.FloatField(min_value=-90, max_value=90)
    longitude = forms.FloatField(min_value=-180, max_value=180)
    radius_km = forms.FloatField(
        min_value=0.1,
        max_value=500,
        label="Radius (km)",
    )

    class Meta:
        model = WatchedArea
        fields = ["name", "latitude", "longitude", "radius_km"]