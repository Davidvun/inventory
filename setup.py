#!/usr/bin/env python
"""
Setup Script for Multi-Tenant Inventory Management System
This script automates the initial setup process
"""
import os
import sys
import django

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'inventory_system.settings')
django.setup()

from accounts.models import Role


def create_default_roles():
    """Create default roles with permissions"""
    print("\n=== Creating Default Roles ===\n")
    
    roles_data = {
        'OWNER': {
            'description': 'Full access to all business functions',
            'can_manage_inventory': True,
            'can_manage_sales': True,
            'can_manage_expenses': True,
            'can_manage_users': True,
            'can_view_reports': True,
            'can_manage_business_settings': True,
        },
        'SALES_MANAGER': {
            'description': 'Manage sales and view reports',
            'can_manage_inventory': False,
            'can_manage_sales': True,
            'can_manage_expenses': False,
            'can_manage_users': False,
            'can_view_reports': True,
            'can_manage_business_settings': False,
        },
        'STOCK_MANAGER': {
            'description': 'Manage inventory and stock',
            'can_manage_inventory': True,
            'can_manage_sales': False,
            'can_manage_expenses': False,
            'can_manage_users': False,
            'can_view_reports': True,
            'can_manage_business_settings': False,
        },
        'ACCOUNTANT': {
            'description': 'Manage expenses and view financial reports',
            'can_manage_inventory': False,
            'can_manage_sales': False,
            'can_manage_expenses': True,
            'can_manage_users': False,
            'can_view_reports': True,
            'can_manage_business_settings': False,
        },
        'VIEWER': {
            'description': 'Read-only access to all modules',
            'can_manage_inventory': False,
            'can_manage_sales': False,
            'can_manage_expenses': False,
            'can_manage_users': False,
            'can_view_reports': True,
            'can_manage_business_settings': False,
        },
    }
    
    created_count = 0
    existing_count = 0
    
    for role_name, permissions in roles_data.items():
        role, created = Role.objects.get_or_create(
            name=role_name,
            defaults=permissions
        )
        
        if created:
            print(f"✓ Created role: {role_name}")
            created_count += 1
        else:
            print(f"○ Role already exists: {role_name}")
            existing_count += 1
    
    print(f"\nSummary: {created_count} roles created, {existing_count} already existed")
    return True


def create_directories():
    """Create necessary directories"""
    print("\n=== Creating Required Directories ===\n")
    
    directories = [
        'static',
        'media',
        'media/products',
        'media/profile_pictures',
        'media/business_logos',
        'media/receipts',
        'staticfiles',
        'templates',
    ]
    
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"✓ Created directory: {directory}")
    
    return True


def main():
    """Main setup function"""
    print("=" * 60)
    print("Multi-Tenant Inventory Management System - Setup")
    print("=" * 60)
    
    try:
        # Create directories
        if not create_directories():
            print("\n✗ Failed to create directories")
            return False
        
        # Create default roles
        if not create_default_roles():
            print("\n✗ Failed to create roles")
            return False
        
        print("\n" + "=" * 60)
        print("Setup completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Run: python manage.py createsuperuser")
        print("2. Run: python manage.py runserver")
        print("3. Visit: http://127.0.0.1:8000")
        print("\nFor detailed instructions, see INSTALLATION_GUIDE.md")
        
        return True
        
    except Exception as e:
        print(f"\n✗ Setup failed with error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
