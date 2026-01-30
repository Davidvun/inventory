from django.contrib import admin
from .models import Category, Product, StockMovement, StockAlert

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'business', 'parent', 'created_at']
    list_filter = ['business', 'created_at']
    search_fields = ['name']

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'sku', 'business', 'category', 'quantity', 'selling_price', 'is_active']
    list_filter = ['business', 'category', 'is_active', 'created_at']
    search_fields = ['name', 'sku', 'barcode']

@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = ['product', 'movement_type', 'quantity', 'reason', 'created_at']
    list_filter = ['movement_type', 'reason', 'created_at']
    search_fields = ['product__name', 'reference_number']
    date_hierarchy = 'created_at'

@admin.register(StockAlert)
class StockAlertAdmin(admin.ModelAdmin):
    list_display = ['product', 'business', 'is_read', 'created_at']
    list_filter = ['is_read', 'created_at']
