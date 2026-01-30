"""
Expenses Models - Business Expense Tracking
"""
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class ExpenseCategory(models.Model):
    """Expense Categories"""
    
    business = models.ForeignKey('businesses.Business', on_delete=models.CASCADE, related_name='expense_categories')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'expense_categories'
        verbose_name_plural = 'Expense Categories'
        unique_together = ['business', 'name']
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Expense(models.Model):
    """
    Expense Model - Tracks business expenses
    """
    
    PAYMENT_METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('MOBILE_MONEY', 'Mobile Money'),
        ('BANK_TRANSFER', 'Bank Transfer'),
        ('CARD', 'Card'),
        ('CHECK', 'Check'),
    ]
    
    business = models.ForeignKey('businesses.Business', on_delete=models.CASCADE, related_name='expenses')
    category = models.ForeignKey(ExpenseCategory, on_delete=models.SET_NULL, null=True, blank=True, related_name='expenses')
    
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    amount = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))]
    )
    
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    payment_reference = models.CharField(max_length=100, blank=True)
    
    # Receipt/Proof
    receipt = models.ImageField(upload_to='receipts/', blank=True, null=True)
    
    # Vendor info
    vendor = models.CharField(max_length=200, blank=True)
    
    # Tracking
    expense_date = models.DateField()
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='expenses_created')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'expenses'
        ordering = ['-expense_date', '-created_at']
        indexes = [
            models.Index(fields=['business', 'expense_date']),
            models.Index(fields=['business', 'category']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.amount}"
