from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from .models import Report

@login_required
def reports_home(request):
    reports = Report.objects.all()
    return render(request, "reports/index.html", {
        "reports": reports
    })

@login_required
def delete_report(request, report_id):
    report = get_object_or_404(Report, id=report_id)
    report.delete()
    return redirect("reports")
