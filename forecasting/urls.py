from django.urls import path
from . import views

urlpatterns = [
    # Generate forecast
    path("generate/", views.generate_forecast, name="generate_forecast"),

    # Forecast list
    path("list/", views.forecast_list, name="forecast_list"),

    # Reports
    path("reports/", views.reports, name="forecast_reports"),
    path("reports/delete/<int:report_id>/", views.delete_forecast, name="delete_forecast"),

    # Delete forecast (from list page)
    path("delete/<int:id>/", views.delete_forecast, name="delete_forecast"),

    # Exports
    path("export/excel/", views.export_excel, name="export_excel"),
    path("export/pdf/", views.export_pdf, name="export_pdf"),
]
