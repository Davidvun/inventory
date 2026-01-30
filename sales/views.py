from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Sale, SaleItem

@login_required
def sales_list(request):
    sales = Sale.objects.filter(business=request.user.business).order_by('-sale_date')
    return render(request, 'sales/sales_list.html', {'sales': sales})

@login_required
def add_sale(request):
    if request.method == 'POST':
        # Sale creation logic here
        pass
    return render(request, 'sales/add_sale.html')

@login_required
def sale_detail(request, sale_id):
    sale = Sale.objects.get(id=sale_id, business=request.user.business)
    return render(request, 'sales/sale_detail.html', {'sale': sale})
