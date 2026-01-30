from django.contrib import admin
from .models import ExpenseCategory, Expense

@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'business', 'created_at']
    list_filter = ['business', 'created_at']

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ['title', 'business', 'amount', 'category', 'expense_date']
    list_filter = ['business', 'category', 'payment_method', 'expense_date']
    search_fields = ['title', 'vendor']
    date_hierarchy = 'expense_date'
