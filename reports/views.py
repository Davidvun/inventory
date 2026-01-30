"""
Reports Views - Business Analytics and Reporting
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, F, Q
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal

from inventory.models import Product, StockMovement
from sales.models import Sale, SaleItem
from expenses.models import Expense
from businesses.models import Capital


def check_reports_permission(user):
    """Check if user has permission to view reports"""
    if user.is_business_owner():
        return True
    user_roles = user.user_roles.filter(is_active=True)
    return any(ur.role.can_view_reports for ur in user_roles)


@login_required
def reports_dashboard(request):
    """Main reports dashboard"""
    if request.user.is_super_admin():
        messages.error(request, 'Access denied.')
        return redirect('admin_dashboard')
    
    if not check_reports_permission(request.user):
        messages.error(request, 'You do not have permission to view reports.')
        return redirect('dashboard')
    
    business = request.user.business
    
    # Date range
    today = timezone.now().date()
    start_date = today.replace(day=1)  # First day of current month
    end_date = today
    
    # Custom date range from request
    if request.GET.get('start_date'):
        start_date = datetime.strptime(request.GET.get('start_date'), '%Y-%m-%d').date()
    if request.GET.get('end_date'):
        end_date = datetime.strptime(request.GET.get('end_date'), '%Y-%m-%d').date()
    
    # Sales statistics
    sales = Sale.objects.filter(
        business=business,
        status='COMPLETED',
        sale_date__date__range=[start_date, end_date]
    )
    
    total_sales = sales.aggregate(total=Sum('total_amount'))['total'] or Decimal('0')
    sales_count = sales.count()
    
    # Expenses
    expenses = Expense.objects.filter(
        business=business,
        expense_date__range=[start_date, end_date]
    )
    total_expenses = expenses.aggregate(total=Sum('amount'))['total'] or Decimal('0')
    
    # Profit calculation
    sales_items = SaleItem.objects.filter(
        sale__business=business,
        sale__status='COMPLETED',
        sale__sale_date__date__range=[start_date, end_date]
    )
    
    # Calculate cost of goods sold
    cogs = sum([
        item.quantity * item.product.cost_price 
        for item in sales_items
    ])
    
    gross_profit = total_sales - Decimal(str(cogs))
    net_profit = gross_profit - total_expenses
    
    # Inventory statistics
    products = Product.objects.filter(business=business, is_active=True)
    total_products = products.count()
    low_stock_products = [p for p in products if p.is_low_stock()]
    out_of_stock = products.filter(quantity=0).count()
    
    # Inventory value
    inventory_value = sum([p.get_stock_value() for p in products])
    
    # Top selling products
    top_products = SaleItem.objects.filter(
        sale__business=business,
        sale__status='COMPLETED',
        sale__sale_date__date__range=[start_date, end_date]
    ).values('product__name').annotate(
        total_qty=Sum('quantity'),
        total_amount=Sum('subtotal')
    ).order_by('-total_qty')[:10]
    
    # Capital
    capital_transactions = Capital.objects.filter(business=business)
    initial = capital_transactions.filter(transaction_type='INITIAL').aggregate(Sum('amount'))['amount__sum'] or 0
    injections = capital_transactions.filter(transaction_type='INJECTION').aggregate(Sum('amount'))['amount__sum'] or 0
    withdrawals = capital_transactions.filter(transaction_type='WITHDRAWAL').aggregate(Sum('amount'))['amount__sum'] or 0
    total_capital = initial + injections - withdrawals
    
    context = {
        'start_date': start_date,
        'end_date': end_date,
        'total_sales': total_sales,
        'sales_count': sales_count,
        'total_expenses': total_expenses,
        'gross_profit': gross_profit,
        'net_profit': net_profit,
        'profit_margin': (net_profit / total_sales * 100) if total_sales > 0 else 0,
        'total_products': total_products,
        'low_stock_count': len(low_stock_products),
        'out_of_stock': out_of_stock,
        'inventory_value': inventory_value,
        'top_products': top_products,
        'total_capital': total_capital,
    }
    
    return render(request, 'reports/dashboard.html', context)


@login_required
def profit_loss_report(request):
    """Detailed Profit & Loss Report"""
    if not check_reports_permission(request.user):
        messages.error(request, 'You do not have permission to view reports.')
        return redirect('dashboard')
    
    # Implementation for detailed P&L report
    return render(request, 'reports/profit_loss.html')


@login_required
def sales_report(request):
    """Detailed Sales Report"""
    if not check_reports_permission(request.user):
        messages.error(request, 'You do not have permission to view reports.')
        return redirect('dashboard')
    
    # Implementation for detailed sales report
    return render(request, 'reports/sales_report.html')
