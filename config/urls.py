from django.contrib import admin
from django.urls import path, include
from django.contrib.auth import views as auth_views
from accounts.views import register

urlpatterns = [
    # Admin
    path("admin/", admin.site.urls),

    # Apps
    path("sales/", include("sales.urls")),
    path("forecast/", include("forecasting.urls")),


    # Dashboard (home)
    path("", include("dashboard.urls")),

    # Authentication
    path(
        "login/",
        auth_views.LoginView.as_view(template_name="login.html"),
        name="login"
    ),
    path(
        "logout/",
        auth_views.LogoutView.as_view(),
        name="logout"
    ),

    # Registration
    path("register/", register, name="register"),

    # Settings
    path("settings/", include("settings.urls")),

    # Reports
    path("reports/", include("reports.urls")),

    # Alerts
    path("alerts/", include("alerts.urls")),

]
