"""
Accounts Models - Custom User with Multi-Tenant Support
Implements Role-Based Access Control (RBAC)
"""
from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.utils.translation import gettext_lazy as _


class UserManager(BaseUserManager):
    """Custom user manager for email-based authentication"""
    
    def create_user(self, email, password=None, **extra_fields):
        """Create and save a regular user"""
        if not email:
            raise ValueError(_('The Email field must be set'))
        email = self.normalize_email(email)
        user = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user
    
    def create_superuser(self, email, password=None, **extra_fields):
        """Create and save a superuser"""
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        extra_fields.setdefault('is_active', True)
        extra_fields.setdefault('user_type', 'SUPER_ADMIN')
        
        if extra_fields.get('is_staff') is not True:
            raise ValueError(_('Superuser must have is_staff=True.'))
        if extra_fields.get('is_superuser') is not True:
            raise ValueError(_('Superuser must have is_superuser=True.'))
        
        return self.create_user(email, password, **extra_fields)


class User(AbstractUser):
    """
    Custom User Model
    - Email-based authentication
    - Multi-tenant support via business relationship
    - Role-based access control
    """
    
    USER_TYPE_CHOICES = [
        ('SUPER_ADMIN', 'Super Admin'),  # Platform owner
        ('BUSINESS_OWNER', 'Business Owner'),  # Tenant owner
        ('BUSINESS_STAFF', 'Business Staff'),  # Tenant staff
    ]
    
    # Remove username, use email instead
    username = None
    email = models.EmailField(_('email address'), unique=True)
    
    # Additional fields
    user_type = models.CharField(max_length=20, choices=USER_TYPE_CHOICES, default='BUSINESS_STAFF')
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    
    # Business relationship - null for super admin
    business = models.ForeignKey(
        'businesses.Business',
        on_delete=models.CASCADE,
        related_name='users',
        null=True,
        blank=True,
        help_text='Business this user belongs to. Null for Super Admin.'
    )
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    last_login_at = models.DateTimeField(null=True, blank=True)
    
    # Email as username
    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = []
    
    objects = UserManager()
    
    class Meta:
        db_table = 'users'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['business', 'user_type']),
        ]
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.email})"
    
    def get_full_name(self):
        """Return full name or email if name is not set"""
        full_name = super().get_full_name()
        return full_name if full_name else self.email
    
    def is_super_admin(self):
        """Check if user is platform super admin"""
        return self.user_type == 'SUPER_ADMIN'
    
    def is_business_owner(self):
        """Check if user is business owner"""
        return self.user_type == 'BUSINESS_OWNER'
    
    def is_business_staff(self):
        """Check if user is business staff"""
        return self.user_type == 'BUSINESS_STAFF'


class Role(models.Model):
    """
    Role model for RBAC
    Defines permissions for different user roles within a business
    """
    
    ROLE_CHOICES = [
        ('OWNER', 'Owner'),  # Full access
        ('SALES_MANAGER', 'Sales Manager'),  # Sales only
        ('STOCK_MANAGER', 'Stock Manager'),  # Inventory only
        ('ACCOUNTANT', 'Accountant'),  # Expenses and reports
        ('VIEWER', 'Viewer'),  # Read-only access
    ]
    
    name = models.CharField(max_length=50, choices=ROLE_CHOICES, unique=True)
    description = models.TextField(blank=True)
    
    # Permissions
    can_manage_inventory = models.BooleanField(default=False)
    can_manage_sales = models.BooleanField(default=False)
    can_manage_expenses = models.BooleanField(default=False)
    can_manage_users = models.BooleanField(default=False)
    can_view_reports = models.BooleanField(default=False)
    can_manage_business_settings = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'roles'
        ordering = ['name']
    
    def __str__(self):
        return self.get_name_display()
    
    @classmethod
    def get_default_permissions(cls, role_name):
        """Get default permissions for a role"""
        permissions = {
            'OWNER': {
                'can_manage_inventory': True,
                'can_manage_sales': True,
                'can_manage_expenses': True,
                'can_manage_users': True,
                'can_view_reports': True,
                'can_manage_business_settings': True,
            },
            'SALES_MANAGER': {
                'can_manage_inventory': False,
                'can_manage_sales': True,
                'can_manage_expenses': False,
                'can_manage_users': False,
                'can_view_reports': True,
                'can_manage_business_settings': False,
            },
            'STOCK_MANAGER': {
                'can_manage_inventory': True,
                'can_manage_sales': False,
                'can_manage_expenses': False,
                'can_manage_users': False,
                'can_view_reports': True,
                'can_manage_business_settings': False,
            },
            'ACCOUNTANT': {
                'can_manage_inventory': False,
                'can_manage_sales': False,
                'can_manage_expenses': True,
                'can_manage_users': False,
                'can_view_reports': True,
                'can_manage_business_settings': False,
            },
            'VIEWER': {
                'can_manage_inventory': False,
                'can_manage_sales': False,
                'can_manage_expenses': False,
                'can_manage_users': False,
                'can_view_reports': True,
                'can_manage_business_settings': False,
            },
        }
        return permissions.get(role_name, {})


class UserRole(models.Model):
    """
    User-Role relationship for assigning roles to users within their business
    """
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_roles')
    role = models.ForeignKey(Role, on_delete=models.CASCADE, related_name='user_roles')
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_roles')
    assigned_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    
    class Meta:
        db_table = 'user_roles'
        unique_together = ['user', 'role']
        ordering = ['-assigned_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.role.name}"
