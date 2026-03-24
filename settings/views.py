from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import SystemSettings

@login_required
def system_settings(request):
    settings, created = SystemSettings.objects.get_or_create(id=1)

    if request.method == "POST":
        settings.stock_threshold = request.POST.get("stock_threshold")
        settings.default_forecast_days = request.POST.get("default_forecast_days")
        settings.default_model = request.POST.get("default_model")
        settings.save()
        return redirect("settings")

    return render(request, "settings/settings.html", {
        "settings": settings
    })
