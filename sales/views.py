from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
import pandas as pd

from .models import Sale, Product


def is_admin(user):
    return user.groups.filter(name="Admin").exists()


@login_required
@user_passes_test(is_admin)
def upload_sales(request):
    if request.method == "POST":
        file = request.FILES.get("file")
        product_name = request.POST.get("product")

        if not file:
            return render(request, "sales/upload.html", {
                "error": "Please upload a file"
            })

        if not product_name:
            return render(request, "sales/upload.html", {
                "error": "Enter product name"
            })

        product, _ = Product.objects.get_or_create(name=product_name)

        if file.name.endswith(".csv"):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        for _, row in df.iterrows():
            Sale.objects.create(
                product=product,
                date=pd.to_datetime(row["date"]).date(),
                quantity=int(row["quantity"])
            )

        return redirect("/sales/upload/")

    return render(request, "sales/upload.html")
