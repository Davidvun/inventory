"""
Inventory Models - Product and Stock Management
All inventory is tenant-specific (linked to business)
"""
from django.db import models
from django.core.validators import MinValueValidator
from decimal import Decimal


class Category(models.Model):
    """Product Categories"""
    
    business = models.ForeignKey('businesses.Business', on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True)
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subcategories')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'Categories'
        unique_together = ['business', 'name']
        ordering = ['name']
    
    def __str__(self):
        return self.name


class Product(models.Model):
    """
    Product Model - Represents items in inventory
    Each product belongs to a specific business (tenant)
    """
    
    business = models.ForeignKey('businesses.Business', on_delete=models.CASCADE, related_name='products')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    
    # Product information
    name = models.CharField(max_length=200)
    sku = models.CharField(max_length=100, help_text='Stock Keeping Unit - unique product code')
    barcode = models.CharField(max_length=100, blank=True, help_text='Barcode for scanning')
    description = models.TextField(blank=True)
    image = models.ImageField(upload_to='products/', blank=True, null=True)
    
    # Pricing
    cost_price = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text='Cost price (what you bought it for)'
    )
    selling_price = models.DecimalField(
        max_digits=15,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.00'))],
        help_text='Selling price (what you sell it for)'
    )
    
    # Stock information
    quantity = models.IntegerField(
        default=0,
        validators=[MinValueValidator(0)],
        help_text='Current quantity in stock'
    )
    reorder_level = models.IntegerField(
        default=10,
        validators=[MinValueValidator(0)],
        help_text='Minimum quantity before reordering'
    )
    
    # Additional details
    unit = models.CharField(max_length=20, default='pcs', help_text='Unit of measurement (pcs, kg, liters, etc.)')
    supplier = models.CharField(max_length=200, blank=True)
    location = models.CharField(max_length=100, blank=True, help_text='Warehouse location')
    
    # Status
    is_active = models.BooleanField(default=True)
    
    # Tracking
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, related_name='created_products')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'products'
        unique_together = ['business', 'sku']
        ordering = ['name']
        indexes = [
            models.Index(fields=['business', 'sku']),
            models.Index(fields=['business', 'name']),
            models.Index(fields=['business', 'category']),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.sku})"
    
    def is_low_stock(self):
        """Check if product is below reorder level"""
        return self.quantity <= self.reorder_level
    
    def get_profit_margin(self):
        """Calculate profit margin"""
        if self.cost_price == 0:
            return 0
        profit = self.selling_price - self.cost_price
        margin = (profit / self.cost_price) * 100
        return round(margin, 2)
    
    def get_stock_value(self):
        """Calculate total value of stock"""
        return self.quantity * self.cost_price


class StockMovement(models.Model):
    """
    Stock Movement Model - Tracks all inventory changes
    Records every stock in/out transaction
    """
    
    MOVEMENT_TYPE_CHOICES = [
        ('STOCK_IN', 'Stock In'),
        ('STOCK_OUT', 'Stock Out'),
        ('ADJUSTMENT', 'Adjustment'),
    ]
    
    REASON_CHOICES = [
        ('PURCHASE', 'Purchase from Supplier'),
        ('SALE', 'Sale to Customer'),
        ('RETURN', 'Return from Customer'),
        ('DAMAGE', 'Damaged/Spoiled'),
        ('THEFT', 'Theft/Loss'),
        ('ADJUSTMENT', 'Stock Adjustment'),
        ('INITIAL', 'Initial Stock'),
        ('TRANSFER', 'Transfer'),
        ('OTHER', 'Other'),
    ]
    
    business = models.ForeignKey('businesses.Business', on_delete=models.CASCADE, related_name='stock_movements')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_movements')
    
    movement_type = models.CharField(max_length=20, choices=MOVEMENT_TYPE_CHOICES)
    quantity = models.IntegerField(validators=[MinValueValidator(1)])
    reason = models.CharField(max_length=20, choices=REASON_CHOICES)
    reference_number = models.CharField(max_length=100, blank=True, help_text='Invoice/PO number, etc.')
    
    # Stock levels
    quantity_before = models.IntegerField()
    quantity_after = models.IntegerField()
    
    notes = models.TextField(blank=True)
    
    # Tracking
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'stock_movements'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['business', 'product']),
            models.Index(fields=['business', 'movement_type']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.product.name} - {self.movement_type} - {self.quantity}"
    
    def save(self, *args, **kwargs):
        """Override save to update product quantity"""
        if not self.pk:  # Only on creation
            # Record quantity before
            self.quantity_before = self.product.quantity
            
            # Update product quantity
            if self.movement_type == 'STOCK_IN':
                self.product.quantity += self.quantity
            elif self.movement_type == 'STOCK_OUT':
                self.product.quantity -= self.quantity
            elif self.movement_type == 'ADJUSTMENT':
                # Adjustment can be positive or negative
                # If quantity is negative, it's a deduction
                if self.quantity < 0:
                    self.product.quantity += self.quantity  # Adding negative value
                else:
                    self.product.quantity = self.quantity  # Set to specific value
            
            # Ensure quantity doesn't go negative
            if self.product.quantity < 0:
                self.product.quantity = 0
            
            # Record quantity after
            self.quantity_after = self.product.quantity
            
            # Save product
            self.product.save()
        
        super().save(*args, **kwargs)


class StockAlert(models.Model):
    """
    Stock Alert Model - Notifications for low stock
    """
    
    business = models.ForeignKey('businesses.Business', on_delete=models.CASCADE, related_name='stock_alerts')
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='stock_alerts')
    
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    read_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True, blank=True, related_name='read_alerts')
    read_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'stock_alerts'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Alert: {self.product.name} is low"
