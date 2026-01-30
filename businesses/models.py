"""
Businesses Models - Multi-Tenant Business Management
Each business is an isolated tenant with its own data
"""
from django.db import models
from django.utils.text import slugify


class Business(models.Model):
    """
    Business Model - Represents a tenant in the multi-tenant system
    Each business is isolated and has its own users, inventory, sales, etc.
    """
    
    INDUSTRY_CHOICES = [
        ('retail', 'Retail'),
        ('wholesale', 'Wholesale'),
        ('restaurant', 'Restaurant'),
        ('pharmacy', 'Pharmacy'),
        ('electronics', 'Electronics'),
        ('fashion', 'Fashion & Apparel'),
        ('grocery', 'Grocery'),
        ('hardware', 'Hardware'),
        ('beauty', 'Beauty & Cosmetics'),
        ('other', 'Other'),
    ]
    
    name = models.CharField(max_length=200, unique=True)
    slug = models.SlugField(max_length=200, unique=True, blank=True)
    industry = models.CharField(max_length=50, choices=INDUSTRY_CHOICES, default='other')
    description = models.TextField(blank=True)
    logo = models.ImageField(upload_to='business_logos/', blank=True, null=True)
    
    # Owner reference (set after user creation)
    owner = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_business'
    )
    
    # Contact information
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)
    
    # Business status
    is_active = models.BooleanField(default=True)
    is_suspended = models.BooleanField(default=False)
    suspension_reason = models.TextField(blank=True)
    suspended_at = models.DateTimeField(null=True, blank=True)
    
    # Subscription info (for future use)
    subscription_plan = models.CharField(max_length=50, default='free')
    subscription_expires_at = models.DateTimeField(null=True, blank=True)
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'businesses'
        ordering = ['-created_at']
        verbose_name_plural = 'Businesses'
        indexes = [
            models.Index(fields=['slug']),
            models.Index(fields=['is_active', 'is_suspended']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = slugify(self.name)
        super().save(*args, **kwargs)
    
    def suspend(self, reason=''):
        """Suspend the business"""
        from django.utils import timezone
        self.is_suspended = True
        self.is_active = False
        self.suspension_reason = reason
        self.suspended_at = timezone.now()
        self.save()
    
    def activate(self):
        """Activate the business"""
        self.is_suspended = False
        self.is_active = True
        self.suspension_reason = ''
        self.suspended_at = None
        self.save()
    
    def get_total_users(self):
        """Get total users in this business"""
        return self.users.count()
    
    def get_active_users(self):
        """Get active users in this business"""
        return self.users.filter(is_active=True).count()


class BusinessSettings(models.Model):
    """
    Business-specific settings and configurations
    """
    
    business = models.OneToOneField(Business, on_delete=models.CASCADE, related_name='settings')
    
    # Currency settings
    currency = models.CharField(max_length=10, default='USD')
    currency_symbol = models.CharField(max_length=5, default='$')
    
    # Tax settings
    tax_enabled = models.BooleanField(default=False)
    tax_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0)
    tax_name = models.CharField(max_length=50, default='VAT')
    
    # Invoice settings
    invoice_prefix = models.CharField(max_length=10, default='INV')
    invoice_number_start = models.IntegerField(default=1000)
    
    # Notification settings
    low_stock_alert = models.BooleanField(default=True)
    low_stock_threshold = models.IntegerField(default=10)
    
    # Receipt settings
    receipt_header = models.TextField(blank=True)
    receipt_footer = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'business_settings'
    
    def __str__(self):
        return f"Settings for {self.business.name}"


class Capital(models.Model):
    """
    Capital tracking for business finances
    Tracks initial capital, injections, and withdrawals
    """
    
    TRANSACTION_TYPE_CHOICES = [
        ('INITIAL', 'Initial Capital'),
        ('INJECTION', 'Capital Injection'),
        ('WITHDRAWAL', 'Owner Withdrawal'),
    ]
    
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='capital_transactions')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    amount = models.DecimalField(max_digits=15, decimal_places=2)
    description = models.TextField(blank=True)
    reference_number = models.CharField(max_length=50, blank=True)
    
    # User who made the transaction
    created_by = models.ForeignKey('accounts.User', on_delete=models.SET_NULL, null=True)
    
    # Timestamps
    transaction_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'capital_transactions'
        ordering = ['-transaction_date', '-created_at']
    
    def __str__(self):
        return f"{self.business.name} - {self.transaction_type} - {self.amount}"


class Complaint(models.Model):
    """
    Customer complaints and suggestions for super admin review
    """
    
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('REVIEWING', 'Under Review'),
        ('RESOLVED', 'Resolved'),
        ('CLOSED', 'Closed'),
    ]
    
    business = models.ForeignKey(Business, on_delete=models.CASCADE, related_name='complaints')
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE, related_name='complaints')
    
    subject = models.CharField(max_length=200)
    message = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='PENDING')
    
    # Admin response
    admin_response = models.TextField(blank=True)
    responded_by = models.ForeignKey(
        'accounts.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='responded_complaints'
    )
    responded_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'complaints'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.business.name} - {self.subject}"
