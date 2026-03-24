from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import HttpResponse
from datetime import timedelta
import pandas as pd
import numpy as np

from statsmodels.tsa.arima.model import ARIMA
from prophet import Prophet
from openpyxl import Workbook

# PDF imports
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

from sales.models import Sale, Product
from .models import Forecast, StockAlert


# ===============================
# ✅ Allow Admin OR Analyst
# ===============================
def is_admin_or_analyst(user):
    return user.groups.filter(name__in=["Admin", "Analyst"]).exists()


# ===============================
# ✅ Translate RMSE into BUSINESS language
# ===============================
def interpret_rmse(rmse):
    if rmse < 2:
        return "Excellent"
    elif rmse < 5:
        return "Good"
    elif rmse < 10:
        return "Fair"
    else:
        return "Poor"


# ===============================
# 📊 Generate Forecast
# ===============================
@login_required
@user_passes_test(is_admin_or_analyst)
def generate_forecast(request):
    products = Product.objects.all()

    if request.method == "POST":
        product_id = request.POST.get("product")
        days = int(request.POST.get("days"))
        model_type = request.POST.get("model", "ARIMA")

        product = Product.objects.get(id=product_id)
        sales = Sale.objects.filter(product=product).order_by("date")

        if sales.count() < 5:
            return render(request, "forecasting/generate.html", {
                "products": products,
                "error": "Not enough data. Please upload at least 5 days of sales."
            })

        df = pd.DataFrame(list(sales.values("date", "quantity")))
        df["date"] = pd.to_datetime(df["date"])
        df = df.groupby("date").sum()
        df = df.asfreq("D")
        df["quantity"] = df["quantity"].ffill()

        # 🔹 ARIMA
        if model_type == "ARIMA":
            model = ARIMA(df["quantity"], order=(1, 1, 1))
            model_fit = model.fit()
            forecast = model_fit.forecast(steps=days).values

            actual = df["quantity"].values[-len(forecast):]
            predicted = forecast[:len(actual)]
            rmse = np.sqrt(np.mean((actual - predicted) ** 2))

        # 🔹 PROPHET
        elif model_type == "PROPHET":
            prophet_df = df.reset_index()
            prophet_df.columns = ["ds", "y"]

            m = Prophet(daily_seasonality=True)
            m.fit(prophet_df)

            future = m.make_future_dataframe(periods=days)
            forecast_df = m.predict(future)
            forecast = forecast_df["yhat"].tail(days).values

            predicted = m.predict(prophet_df)["yhat"].values
            actual = prophet_df["y"].values
            rmse = np.sqrt(np.mean((actual - predicted) ** 2))

        else:
            return render(request, "forecasting/generate.html", {
                "products": products,
                "error": "Invalid model selected."
            })

        accuracy_level = interpret_rmse(rmse)
        last_date = df.index[-1]
        results = []

        for i, value in enumerate(forecast):
            date = last_date + timedelta(days=i + 1)
            qty = max(0, int(value))

            Forecast.objects.create(
                product=product,
                model_type=model_type,
                forecast_date=date,
                predicted_qty=qty,
                rmse=round(rmse, 2)
            )

            if qty > product.stock:
                StockAlert.objects.create(
                    product=product,
                    alert_date=date,
                    forecast_qty=qty,
                    stock=product.stock,
                    status="UNREAD"
                )

            results.append((date, qty))

        return render(request, "forecasting/result.html", {
            "product": product,
            "results": results,
            "rmse": round(rmse, 2),
            "accuracy": accuracy_level,
            "model_type": model_type
        })

    return render(request, "forecasting/generate.html", {
        "products": products
    })


# ===============================
# 📋 Forecast List
# ===============================
@login_required
def forecast_list(request):
    forecasts = Forecast.objects.select_related("product").order_by("-forecast_date")
    return render(request, "forecasting/forecast_list.html", {
        "forecasts": forecasts
    })


# ===============================
# 📑 Reports
# ===============================
@login_required
def reports(request):
    forecasts = Forecast.objects.select_related("product").order_by("-forecast_date")
    products = Product.objects.all()

    product_id = request.GET.get("product")
    if product_id:
        forecasts = forecasts.filter(product_id=product_id)

    return render(request, "forecasting/reports.html", {
        "forecasts": forecasts,
        "products": products
    })


# ===============================
# ❌ Delete Forecast (from list)
# ===============================
@login_required
@user_passes_test(is_admin_or_analyst)
def delete_forecast(request, id):
    forecast = get_object_or_404(Forecast, id=id)
    forecast.delete()
    return redirect("forecast_list")


# ===============================
# ❌ Delete Report (from reports page)
# ===============================
@login_required
def delete_report(request, report_id):
    report = get_object_or_404(Forecast, id=report_id)
    report.delete()
    return redirect("forecast_reports")  # make sure URL name exists


# ===============================
# 📥 Export to Excel
# ===============================
@login_required
@user_passes_test(is_admin_or_analyst)
def export_excel(request):
    wb = Workbook()
    ws = wb.active
    ws.title = "Forecast"

    ws.append(["Product", "Model", "Date", "Predicted Quantity", "RMSE"])

    for f in Forecast.objects.all():
        ws.append([
            f.product.name,
            f.model_type,
            f.forecast_date,
            f.predicted_qty,
            f.rmse
        ])

    response = HttpResponse(
        content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )
    response["Content-Disposition"] = 'attachment; filename="forecast.xlsx"'
    wb.save(response)
    return response


# ===============================
# 📄 Export to PDF
# ===============================
@login_required
@user_passes_test(is_admin_or_analyst)
def export_pdf(request):
    response = HttpResponse(content_type="application/pdf")
    response["Content-Disposition"] = 'attachment; filename="forecast.pdf"'

    doc = SimpleDocTemplate(response, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [Paragraph("Forecast Report", styles["Title"])]

    for f in Forecast.objects.all():
        story.append(Paragraph(
            f"{f.product.name} | {f.model_type} | {f.forecast_date} | "
            f"{f.predicted_qty} | RMSE: {f.rmse}",
            styles["Normal"]
        ))

    doc.build(story)
    return response
