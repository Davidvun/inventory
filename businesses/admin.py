"""
Businesses Admin Configuration
"""
from django.contrib import admin
from .models import Business, BusinessSettings, Capital, Complaint


@admin.register(Business)
class BusinessAdmin(admin.ModelAdmin):
    list_display = ['name', 'industry', 'owner', 'is_active', 'is_suspended', 'created_at']
    list_filter = ['industry', 'is_active', 'is_suspended', 'created_at']
    search_fields = ['name', 'owner__email', 'industry']
    date_hierarchy = 'created_at'
    readonly_fields = ['slug', 'created_at', 'updated_at']


@admin.register(BusinessSettings)
class BusinessSettingsAdmin(admin.ModelAdmin):
    list_display = ['business', 'currency', 'tax_enabled', 'tax_rate']
    list_filter = ['tax_enabled', 'low_stock_alert']
    search_fields = ['business__name']


@admin.register(Capital)
class CapitalAdmin(admin.ModelAdmin):
    list_display = ['business', 'transaction_type', 'amount', 'transaction_date', 'created_by']
    list_filter = ['transaction_type', 'transaction_date']
    search_fields = ['business__name', 'description']
    date_hierarchy = 'transaction_date'


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ['business', 'user', 'subject', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['business__name', 'user__email', 'subject', 'message']
    date_hierarchy = 'created_at'
