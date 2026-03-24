from django.db import models

class SystemSettings(models.Model):
    stock_threshold = models.IntegerField(default=5)
    default_forecast_days = models.IntegerField(default=7)
    default_model = models.CharField(
        max_length=20,
        choices=[
            ("ARIMA", "ARIMA"),
            ("PROPHET", "Prophet")
        ],
        default="ARIMA"
    )

    def __str__(self):
        return "System Settings"
