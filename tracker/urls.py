from django.urls import path

from . import views

app_name = "tracker"

urlpatterns = [
    path("", views.map_page, name="map"),
    path("sharks/", views.shark_list, name="shark_list"),
    path("sharks/<int:shark_id>/", views.shark_detail, name="shark_detail"),
    path("api/sharks/latest/", views.latest_sharks_json, name="latest_sharks_json"),
    path("api/sharks/<int:shark_id>/track/", views.shark_track_json, name="shark_track_json"),
    path("signup/", views.signup, name="signup"),
    path("areas/", views.area_list, name="area_list"),
    path("areas/new/", views.area_create, name="area_create"),
    path("areas/<int:area_id>/edit/", views.area_edit, name="area_edit"),
    path("areas/<int:area_id>/delete/", views.area_delete, name="area_delete"),
    path("api/areas/mine/", views.my_areas_json, name="my_areas_json"),
    path("alerts/", views.alert_list, name="alert_list"),
    path("api/sightings/", views.sightings_json, name="sightings_json"),
    
]