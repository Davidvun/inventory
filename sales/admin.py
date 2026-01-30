from django.contrib import admin
from .models import Sale, SaleItem

class SaleItemInline(admin.TabularInline):
    model = SaleItem
    extra = 1

@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = ['invoice_number', 'business', 'total_amount', 'payment_method', 'status', 'sale_date']
    list_filter = ['business', 'status', 'payment_method', 'sale_date']
    search_fields = ['invoice_number', 'customer_name', 'customer_phone']
    inlines = [SaleItemInline]
    date_hierarchy = 'sale_date'

@admin.register(SaleItem)
class SaleItemAdmin(admin.ModelAdmin):
    list_display = ['sale', 'product_name', 'quantity', 'unit_price', 'subtotal']
