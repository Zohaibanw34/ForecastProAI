from django.db import models
from sales.models import Product


class Forecast(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    model_type = models.CharField(max_length=50)
    forecast_date = models.DateField()
    predicted_qty = models.IntegerField()
    rmse = models.FloatField(default=0.0)

    def __str__(self):
        return f"{self.product.name} - {self.forecast_date}"


class StockAlert(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    alert_date = models.DateField()
    forecast_qty = models.IntegerField()
    stock = models.IntegerField()
    status = models.CharField(max_length=20, default="UNREAD")

    def __str__(self):
        return f"{self.product.name} - {self.alert_date}"
