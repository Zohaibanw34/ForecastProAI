from django.urls import path
from .views import alerts_home
from .views import delete_alert  
urlpatterns = [
    path("", alerts_home, name="alerts"),
    path("delete/<int:alert_id>/", delete_alert, name="delete_alert"),
]
