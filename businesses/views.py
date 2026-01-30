"""
Businesses Views - Business Management for Super Admin
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Business, BusinessSettings, Capital, Complaint


@login_required
def business_list(request):
    """List all businesses (Super Admin only)"""
    if not request.user.is_super_admin():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    businesses = Business.objects.all().order_by('-created_at')
    
    # Search
    search = request.GET.get('search')
    if search:
        businesses = businesses.filter(
            Q(name__icontains=search) |
            Q(industry__icontains=search) |
            Q(owner__email__icontains=search)
        )
    
    # Filter by status
    status = request.GET.get('status')
    if status == 'active':
        businesses = businesses.filter(is_active=True, is_suspended=False)
    elif status == 'suspended':
        businesses = businesses.filter(is_suspended=True)
    
    # Pagination
    paginator = Paginator(businesses, 20)
    page_number = request.GET.get('page')
    businesses_page = paginator.get_page(page_number)
    
    context = {
        'businesses': businesses_page,
        'search': search,
        'status': status,
    }
    return render(request, 'businesses/business_list.html', context)


@login_required
def business_detail(request, business_id):
    """View business details (Super Admin only)"""
    if not request.user.is_super_admin():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    business = get_object_or_404(Business, id=business_id)
    users = business.users.all()
    
    context = {
        'business': business,
        'users': users,
    }
    return render(request, 'businesses/business_detail.html', context)


@login_required
def suspend_business(request, business_id):
    """Suspend a business (Super Admin only)"""
    if not request.user.is_super_admin():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    business = get_object_or_404(Business, id=business_id)
    
    if request.method == 'POST':
        reason = request.POST.get('reason', '')
        business.suspend(reason=reason)
        messages.success(request, f'Business "{business.name}" has been suspended.')
        return redirect('business_detail', business_id=business.id)
    
    return render(request, 'businesses/suspend_business.html', {'business': business})


@login_required
def activate_business(request, business_id):
    """Activate a suspended business (Super Admin only)"""
    if not request.user.is_super_admin():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    business = get_object_or_404(Business, id=business_id)
    business.activate()
    messages.success(request, f'Business "{business.name}" has been activated.')
    return redirect('business_detail', business_id=business.id)


@login_required
def business_settings_view(request):
    """View and edit business settings (Business Owner only)"""
    if request.user.is_super_admin():
        messages.error(request, 'Super admin does not have business settings.')
        return redirect('admin_dashboard')
    
    business = request.user.business
    settings, created = BusinessSettings.objects.get_or_create(business=business)
    
    if request.method == 'POST':
        # Update settings
        settings.currency = request.POST.get('currency', settings.currency)
        settings.currency_symbol = request.POST.get('currency_symbol', settings.currency_symbol)
        settings.tax_enabled = request.POST.get('tax_enabled') == 'on'
        settings.tax_rate = request.POST.get('tax_rate', settings.tax_rate)
        settings.tax_name = request.POST.get('tax_name', settings.tax_name)
        settings.invoice_prefix = request.POST.get('invoice_prefix', settings.invoice_prefix)
        settings.low_stock_alert = request.POST.get('low_stock_alert') == 'on'
        settings.low_stock_threshold = request.POST.get('low_stock_threshold', settings.low_stock_threshold)
        settings.receipt_header = request.POST.get('receipt_header', settings.receipt_header)
        settings.receipt_footer = request.POST.get('receipt_footer', settings.receipt_footer)
        
        settings.save()
        messages.success(request, 'Settings updated successfully!')
        return redirect('business_settings')
    
    context = {
        'business': business,
        'settings': settings,
    }
    return render(request, 'businesses/business_settings.html', context)


@login_required
def capital_list(request):
    """View capital transactions"""
    if request.user.is_super_admin():
        messages.error(request, 'Access denied.')
        return redirect('admin_dashboard')
    
    transactions = Capital.objects.filter(business=request.user.business).order_by('-transaction_date')
    
    # Calculate totals
    initial = sum(t.amount for t in transactions.filter(transaction_type='INITIAL'))
    injections = sum(t.amount for t in transactions.filter(transaction_type='INJECTION'))
    withdrawals = sum(t.amount for t in transactions.filter(transaction_type='WITHDRAWAL'))
    total_capital = initial + injections - withdrawals
    
    context = {
        'transactions': transactions,
        'initial': initial,
        'injections': injections,
        'withdrawals': withdrawals,
        'total_capital': total_capital,
    }
    return render(request, 'businesses/capital_list.html', context)


@login_required
def add_capital(request):
    """Add capital transaction (Owner only)"""
    if not request.user.is_business_owner():
        messages.error(request, 'Only business owners can manage capital.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        transaction_type = request.POST.get('transaction_type')
        amount = request.POST.get('amount')
        description = request.POST.get('description')
        transaction_date = request.POST.get('transaction_date')
        
        Capital.objects.create(
            business=request.user.business,
            transaction_type=transaction_type,
            amount=amount,
            description=description,
            transaction_date=transaction_date,
            created_by=request.user
        )
        
        messages.success(request, 'Capital transaction added successfully!')
        return redirect('capital_list')
    
    return render(request, 'businesses/add_capital.html')


@login_required
def complaints_list(request):
    """List all complaints (Super Admin only)"""
    if not request.user.is_super_admin():
        messages.error(request, 'Access denied.')
        return redirect('dashboard')
    
    complaints = Complaint.objects.all().order_by('-created_at')
    
    # Filter by status
    status = request.GET.get('status')
    if status:
        complaints = complaints.filter(status=status)
    
    # Pagination
    paginator = Paginator(complaints, 20)
    page_number = request.GET.get('page')
    complaints_page = paginator.get_page(page_number)
    
    context = {
        'complaints': complaints_page,
        'status': status,
    }
    return render(request, 'businesses/complaints_list.html', context)


@login_required
def submit_complaint(request):
    """Submit a complaint or suggestion"""
    if request.user.is_super_admin():
        messages.error(request, 'Super admin cannot submit complaints.')
        return redirect('admin_dashboard')
    
    if request.method == 'POST':
        subject = request.POST.get('subject')
        message = request.POST.get('message')
        
        Complaint.objects.create(
            business=request.user.business,
            user=request.user,
            subject=subject,
            message=message
        )
        
        messages.success(request, 'Your complaint has been submitted. We will review it shortly.')
        return redirect('dashboard')
    
    return render(request, 'businesses/submit_complaint.html')
