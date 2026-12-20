from django.urls import path

from . import views

app_name = "tracker"

urlpatterns = [
    path("", views.map_page, name="map"),
    path("sharks/", views.shark_list, name="shark_list"),
    path("sharks/<int:shark_id>/", views.shark_detail, name="shark_detail"),
    path("api/sharks/latest/", views.latest_sharks_json, name="latest_sharks_json"),
    path("api/sharks/<int:shark_id>/track/", views.shark_track_json, name="shark_track_json"),
]