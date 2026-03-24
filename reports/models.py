from django.db import models
from sales.models import Product

class Report(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    date = models.DateField()
    value = models.IntegerField()

    def __str__(self):
        return f"{self.product} - {self.date}"
