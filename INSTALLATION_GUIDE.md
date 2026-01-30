# Installation Guide - Multi-Tenant Inventory Management System

This guide will walk you through setting up the Multi-Tenant Inventory Management System from scratch.

## Prerequisites

Before you begin, ensure you have the following installed:

- Python 3.10 or higher
- pip (Python package manager)
- Git (optional, for cloning)
- PostgreSQL (for production) or SQLite (for development)

## Step-by-Step Installation

### Step 1: Get the Project Files

If you have the project files, navigate to the directory:

```bash
cd inventory_saas
```

### Step 2: Create a Virtual Environment

It's recommended to use a virtual environment to isolate project dependencies.

**On Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**On macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your terminal prompt.

### Step 3: Install Dependencies

Install all required Python packages:

```bash
pip install -r requirements.txt
```

This will install:
- Django 4.2
- Django REST Framework
- Pillow (for image handling)
- And other dependencies

### Step 4: Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` file and update the following:
   ```env
   SECRET_KEY=your-randomly-generated-secret-key
   DEBUG=True
   ALLOWED_HOSTS=localhost,127.0.0.1
   ```

To generate a secure SECRET_KEY, run:
```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### Step 5: Database Setup

#### For Development (SQLite - Default)

The project is configured to use SQLite by default. Just run migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

#### For Production (PostgreSQL)

1. Install PostgreSQL and create a database:
   ```sql
   CREATE DATABASE inventory_db;
   CREATE USER inventory_user WITH PASSWORD 'your_password';
   GRANT ALL PRIVILEGES ON DATABASE inventory_db TO inventory_user;
   ```

2. Update `.env` file:
   ```env
   DB_NAME=inventory_db
   DB_USER=inventory_user
   DB_PASSWORD=your_password
   DB_HOST=localhost
   DB_PORT=5432
   ```

3. Update `settings.py` to use PostgreSQL (uncomment PostgreSQL section)

4. Run migrations:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

### Step 6: Create Super Admin Account

Create a super admin account (platform owner):

```bash
python manage.py createsuperuser
```

You'll be prompted for:
- Email address
- Password
- Password confirmation

**Important:** This super admin is the platform owner, not a business owner.

### Step 7: Initialize Default Roles

Open Django shell:
```bash
python manage.py shell
```

Run the following code to create default roles:

```python
from accounts.models import Role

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

for role_name, permissions in roles_data.items():
    role, created = Role.objects.get_or_create(
        name=role_name,
        defaults=permissions
    )
    if created:
        print(f"Created role: {role_name}")
    else:
        print(f"Role already exists: {role_name}")

exit()
```

### Step 8: Create Static and Media Directories

```bash
mkdir -p static media staticfiles
```

### Step 9: Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### Step 10: Run the Development Server

```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000`

## Accessing the Application

### Super Admin Dashboard
1. Navigate to `http://127.0.0.1:8000/admin/`
2. Log in with your super admin credentials
3. You can manage all businesses from here

### User Registration (Business Owner)
1. Navigate to `http://127.0.0.1:8000/register/`
2. Fill in the registration form:
   - Personal details (name, email, password)
   - Business details (name, industry)
3. After registration, you'll be automatically created as a Business Owner
4. Login at `http://127.0.0.1:8000/login/`

### Adding Staff Users
1. Login as Business Owner
2. Navigate to Users section
3. Add new users and assign roles (Sales Manager, Stock Manager, etc.)

## Initial Configuration

### 1. Configure Business Settings

After logging in as a business owner:
1. Go to Settings
2. Configure:
   - Currency and tax settings
   - Invoice numbering
   - Low stock alerts
   - Receipt templates

### 2. Add Product Categories

1. Navigate to Inventory → Categories
2. Add categories like:
   - Electronics
   - Clothing
   - Food & Beverages
   - etc.

### 3. Add Products

1. Navigate to Inventory → Products
2. Add products with:
   - Name and SKU
   - Category
   - Cost and selling prices
   - Initial quantity
   - Reorder level

### 4. Record Initial Capital

1. Navigate to Capital Management
2. Add initial capital transaction
3. This helps with accurate profit calculations

## Troubleshooting

### Common Issues

**Issue: "No module named django"**
- Solution: Make sure you've activated the virtual environment and installed dependencies

**Issue: Database errors**
- Solution: Run migrations again: `python manage.py migrate`

**Issue: Static files not loading**
- Solution: Run `python manage.py collectstatic` again

**Issue: Permission denied errors**
- Solution: Check file permissions, ensure media and static directories are writable

**Issue: "Couldn't import Django"**
- Solution: Ensure Django is installed: `pip install django`

### Getting Help

If you encounter issues:
1. Check the error message carefully
2. Ensure all dependencies are installed
3. Verify database connection
4. Check Django documentation
5. Review the README.md file

## Testing the Installation

### Test 1: Create a Test Business

1. Register a new business account
2. Login as the business owner
3. Navigate to dashboard
4. You should see business statistics (all zeros initially)

### Test 2: Add Test Data

1. Add a product category
2. Add a test product
3. Record a stock movement
4. Create a test sale
5. Add an expense
6. View reports

### Test 3: User Management

1. Add a staff user
2. Assign a role (e.g., Sales Manager)
3. Logout and login as the staff user
4. Verify permissions are working correctly

## Next Steps

After installation:

1. **Customize Settings**: Update business settings to match your requirements
2. **Add Users**: Invite team members and assign roles
3. **Import Data**: If migrating from another system, prepare data import
4. **Train Users**: Familiarize team with the system
5. **Backup**: Set up regular database backups
6. **Monitor**: Set up logging and monitoring

## Production Deployment

For production deployment, see:
- `DEPLOYMENT_GUIDE.md` for detailed deployment instructions
- Security checklist in README.md
- Performance optimization tips

## Updates and Maintenance

### Updating the Application

```bash
# Pull latest changes (if using git)
git pull

# Install any new dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Restart server
```

### Database Backup

Regular backups are crucial:

**SQLite:**
```bash
cp db.sqlite3 db.sqlite3.backup-$(date +%Y%m%d)
```

**PostgreSQL:**
```bash
pg_dump -U inventory_user inventory_db > backup-$(date +%Y%m%d).sql
```

## Support

For additional help:
- Review the comprehensive README.md
- Check Django documentation
- Contact development team

---

**Congratulations!** Your Multi-Tenant Inventory Management System is now installed and ready to use.
