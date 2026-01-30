"""
Inventory Views - Product and Stock Management
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from .models import Product, Category, StockMovement, StockAlert


def check_inventory_permission(user):
    """Check if user has inventory management permission"""
    if user.is_business_owner():
        return True
    user_roles = user.user_roles.filter(is_active=True)
    return any(ur.role.can_manage_inventory for ur in user_roles)


@login_required
def products_list(request):
    """List all products"""
    if request.user.is_super_admin():
        messages.error(request, 'Access denied.')
        return redirect('admin_dashboard')
    
    products = Product.objects.filter(business=request.user.business, is_active=True)
    
    # Search
    search = request.GET.get('search')
    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(sku__icontains=search) | Q(barcode__icontains=search)
        )
    
    # Filter by category
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    # Filter by stock status
    stock_status = request.GET.get('stock_status')
    if stock_status == 'low':
        products = [p for p in products if p.is_low_stock()]
    elif stock_status == 'out':
        products = products.filter(quantity=0)
    
    # Pagination
    paginator = Paginator(products, 20)
    page_number = request.GET.get('page')
    products_page = paginator.get_page(page_number)
    
    categories = Category.objects.filter(business=request.user.business)
    
    context = {
        'products': products_page,
        'categories': categories,
        'search': search,
    }
    return render(request, 'inventory/products_list.html', context)


@login_required
def add_product(request):
    """Add new product"""
    if not check_inventory_permission(request.user):
        messages.error(request, 'You do not have permission to manage inventory.')
        return redirect('products_list')
    
    if request.method == 'POST':
        Product.objects.create(
            business=request.user.business,
            name=request.POST.get('name'),
            sku=request.POST.get('sku'),
            barcode=request.POST.get('barcode', ''),
            description=request.POST.get('description', ''),
            cost_price=request.POST.get('cost_price'),
            selling_price=request.POST.get('selling_price'),
            quantity=request.POST.get('quantity', 0),
            reorder_level=request.POST.get('reorder_level', 10),
            unit=request.POST.get('unit', 'pcs'),
            supplier=request.POST.get('supplier', ''),
            category_id=request.POST.get('category') or None,
            created_by=request.user
        )
        messages.success(request, 'Product added successfully!')
        return redirect('products_list')
    
    categories = Category.objects.filter(business=request.user.business)
    return render(request, 'inventory/add_product.html', {'categories': categories})


@login_required
def stock_movements_list(request):
    """List stock movements"""
    movements = StockMovement.objects.filter(business=request.user.business)
    
    # Filter by product
    product_id = request.GET.get('product')
    if product_id:
        movements = movements.filter(product_id=product_id)
    
    # Pagination
    paginator = Paginator(movements, 30)
    page_number = request.GET.get('page')
    movements_page = paginator.get_page(page_number)
    
    context = {
        'movements': movements_page,
    }
    return render(request, 'inventory/stock_movements.html', context)


@login_required
def add_stock(request):
    """Add stock to product"""
    if not check_inventory_permission(request.user):
        messages.error(request, 'You do not have permission to manage inventory.')
        return redirect('products_list')
    
    if request.method == 'POST':
        product_id = request.POST.get('product')
        product = Product.objects.get(id=product_id, business=request.user.business)
        
        StockMovement.objects.create(
            business=request.user.business,
            product=product,
            movement_type='STOCK_IN',
            quantity=int(request.POST.get('quantity')),
            reason=request.POST.get('reason', 'PURCHASE'),
            reference_number=request.POST.get('reference_number', ''),
            notes=request.POST.get('notes', ''),
            created_by=request.user
        )
        
        messages.success(request, 'Stock added successfully!')
        return redirect('products_list')
    
    products = Product.objects.filter(business=request.user.business, is_active=True)
    return render(request, 'inventory/add_stock.html', {'products': products})
