from django.urls import path
from .views import upload_sales

urlpatterns = [
    path("upload/", upload_sales, name="upload_sales"),
]
