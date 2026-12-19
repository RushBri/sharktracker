from django.urls import path

from . import views

app_name = "tracker"

urlpatterns = [
    path("", views.map_page, name="map"),
    path("api/sharks/latest/", views.latest_sharks_json, name="latest_sharks_json"),
]