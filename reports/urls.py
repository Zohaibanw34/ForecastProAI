from django.urls import path
from .views import reports_home, delete_report

urlpatterns = [
    path("", reports_home, name="reports"),
    path("delete/<int:report_id>/", delete_report, name="delete_report"),
]
