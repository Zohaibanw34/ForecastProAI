from django.urls import path
from .views import system_settings

urlpatterns = [
    path("", system_settings, name="settings"),
]
