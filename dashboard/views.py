from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Avg
import json

from sales.models import Sale, Product
from forecasting.models import Forecast, StockAlert


@login_required
def dashboard(request):
    sales = Sale.objects.all().order_by("date")
    forecasts = Forecast.objects.all().order_by("forecast_date")

    # 📊 KPI METRICS
    product_count = Product.objects.count()
    forecast_count = Forecast.objects.count()
    avg_rmse = Forecast.objects.aggregate(avg=Avg("rmse"))["avg"]

    # 🔔 Unread stock alerts
    alerts = StockAlert.objects.filter(status="UNREAD").order_by("-alert_date")

    # 📈 Chart data
    sales_data = [
        {"date": s.date.strftime("%Y-%m-%d"), "qty": s.quantity}
        for s in sales
    ]

    forecast_data = [
        {"date": f.forecast_date.strftime("%Y-%m-%d"), "qty": f.predicted_qty}
        for f in forecasts
    ]

    return render(request, "dashboard/index.html", {
        "sales_data": json.dumps(sales_data),
        "forecast_data": json.dumps(forecast_data),
        "alerts": alerts,

        # KPI Cards
        "product_count": product_count,
        "forecast_count": forecast_count,
        "avg_rmse": round(avg_rmse, 2) if avg_rmse else None,
    })
