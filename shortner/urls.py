from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("api/shorten/", views.api_shorten, name="api_shorten"),
    path("api/stats/<str:short_url>/", views.api_stats, name="api_stats"),
    path("<str:short_url>/", views.redirect_url, name="redirect_url"),
]
