"""
Sales Models - Sales and Invoice Management
"""
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal
import uuid


class Sale(models.Model):
    """
    Sale Model - Represents a sales transaction
    """
    
    PAYMENT_METHOD_CHOICES = [
        ('CASH', 'Cash'),
        ('MOBILE_MONEY', 'Mobile Money'),
        ('BANK_TRANSFER', 'Bank Transfer'),
        ('CARD', 'Card'),
        ('CREDIT', 'Credit/On Account'),
    ]
    
    STATUS_CHOICES = [
        ('COMPLETED', 'Completed'),
        ('PENDING', 'Pending'),
        ('CANCELLED', 'Cancelled'),
    ]
    
    business = models.ForeignKey('businesses.Business', on_delete=models.CASCADE, related_name='sales')
    invoice_number = models.CharField(max_length=50, unique=True)
    
    # Customer info (optional)
    customer_name = models.CharField(max_length=200, blank=True)
    customer_phone = models.CharField(max_length=20, blank=True)
    customer_email = models.EmailField(blank=True)
    
    # Sale details
    subtotal = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    discount = models.DecimalField(max_digits=15, decimal_places=2, default=0)
    total_amount = models.DecimalField(max_digits=15, decimal_places=2)
    
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES)
    payment_reference = models.CharField(max_length=100, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='COMPLETED')
    notes = models.TextField(blank=True)
    
    # Tracking
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='sales_created')
    sale_date = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'sales'
        ordering = ['-sale_date']
        indexes = [
            models.Index(fields=['business', 'invoice_number']),
            models.Index(fields=['business', 'sale_date']),
            models.Index(fields=['business', 'status']),
        ]
    
    def __str__(self):
        return f"{self.invoice_number} - {self.total_amount}"
    
    @classmethod
    def generate_invoice_number(cls, business):
        """Generate unique invoice number"""
        settings = business.settings
        prefix = settings.invoice_prefix
        last_sale = cls.objects.filter(business=business).order_by('-id').first()
        
        if last_sale and last_sale.invoice_number.startswith(prefix):
            try:
                last_number = int(last_sale.invoice_number.replace(prefix, ''))
                new_number = last_number + 1
            except ValueError:
                new_number = settings.invoice_number_start
        else:
            new_number = settings.invoice_number_start
        
        return f"{prefix}{new_number:06d}"


class SaleItem(models.Model):
    """
    Sale Item Model - Individual items in a sale
    """
    
    sale = models.ForeignKey(Sale, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey('inventory.Product', on_delete=models.PROTECT, related_name='sale_items')
    
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    unit_price = models.DecimalField(max_digits=15, decimal_places=2)
    subtotal = models.DecimalField(max_digits=15, decimal_places=2)
    
    # Store product details at time of sale
    product_name = models.CharField(max_length=200)
    product_sku = models.CharField(max_length=100)
    
    class Meta:
        db_table = 'sale_items'
    
    def __str__(self):
        return f"{self.product_name} x {self.quantity}"
    
    def save(self, *args, **kwargs):
        """Calculate subtotal and store product details"""
        self.subtotal = self.quantity * self.unit_price
        self.product_name = self.product.name
        self.product_sku = self.product.sku
        super().save(*args, **kwargs)
