from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from .models import Alert
from django.shortcuts import get_object_or_404, redirect
from django.views.decorators.http import require_POST

@require_POST
def delete_alert(request, alert_id):
    alert = get_object_or_404(Alert, id=alert_id)
    alert.delete()
    return redirect("alerts")
@login_required
def alerts_home(request):
    alerts = Alert.objects.all().order_by("-created_at")
    return render(request, "alerts/index.html", {
        "alerts": alerts
    })
