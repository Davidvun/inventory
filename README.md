# Multi-Tenant Inventory Management System for SMEs

A production-ready SaaS platform built with Django for managing inventory, sales, expenses, and reports across multiple businesses.

## 🚀 Features

### Multi-Tenancy
- **Complete Data Isolation**: Each business has completely isolated data
- **One Platform, Multiple Businesses**: Single codebase serving multiple tenants
- **Super Admin Dashboard**: Platform owner can manage all businesses
- **Business Suspension**: Ability to suspend/activate business accounts

### Authentication & Authorization
- **Custom User Model**: Email-based authentication
- **Three User Types**:
  - Super Admin (platform owner)
  - Business Owner (tenant owner)
  - Business Staff (tenant employees)
- **Role-Based Access Control (RBAC)**:
  - Owner: Full access to everything
  - Sales Manager: Sales and reports
  - Stock Manager: Inventory management
  - Accountant: Expenses and financial reports
  - Viewer: Read-only access

### Inventory Management
- Product catalog with SKU, barcode, images
- Category management
- Stock tracking with real-time updates
- Stock movements (in/out/adjustments)
- Low stock alerts and reorder levels
- Multi-unit support (pieces, kg, liters, etc.)
- Cost and selling price management
- Profit margin calculations

### Sales Management
- Point of Sale (POS) functionality
- Invoice generation with custom numbering
- Multiple payment methods (cash, mobile money, bank, card, credit)
- Customer information tracking
- Automatic stock deduction on sale
- Sale items with quantity and pricing
- Sales history and tracking

### Expense Management
- Expense categories
- Receipt upload support
- Multiple payment methods
- Vendor tracking
- Date-based expense filtering
- Comprehensive expense reporting

### Capital Tracking
- Initial capital recording
- Capital injections
- Owner withdrawals
- Complete capital transaction history
- Net capital calculation

### Reports & Analytics
- Daily, weekly, monthly sales reports
- Profit & Loss statements
- Inventory valuation
- Top-selling products
- Expense analysis
- Stock movement reports
- Dashboard with key metrics

### Business Management
- Business profile settings
- Currency and tax configuration
- Invoice customization
- Receipt header/footer templates
- Low stock alert settings
- Business suspension/activation

## 📋 Technical Stack

- **Backend**: Python 3.10+, Django 4.2
- **Database**: SQLite (development), PostgreSQL (production recommended)
- **API**: Django REST Framework
- **Authentication**: Django built-in auth with custom user model
- **Frontend**: HTML, Tailwind CSS, JavaScript
- **File Storage**: Django file storage (local/S3)
- **Security**: CSRF protection, XSS protection, SQL injection prevention

## 🏗️ Project Structure

```
inventory_saas/
├── inventory_system/        # Main project settings
│   ├── settings.py         # Django settings
│   ├── urls.py            # URL routing
│   ├── wsgi.py            # WSGI configuration
│   └── asgi.py            # ASGI configuration
├── accounts/               # User authentication & management
│   ├── models.py          # User, Role, UserRole models
│   ├── views.py           # Auth views
│   ├── urls.py            # Auth URLs
│   └── admin.py           # Admin configuration
├── businesses/            # Multi-tenant business management
│   ├── models.py          # Business, Settings, Capital models
│   ├── middleware.py      # Tenant middleware for data isolation
│   ├── views.py           # Business management views
│   └── urls.py            # Business URLs
├── inventory/             # Product & stock management
│   ├── models.py          # Product, Category, StockMovement models
│   ├── views.py           # Inventory views
│   └── urls.py            # Inventory URLs
├── sales/                 # Sales & invoice management
│   ├── models.py          # Sale, SaleItem models
│   ├── views.py           # Sales views
│   └── urls.py            # Sales URLs
├── expenses/              # Expense tracking
│   ├── models.py          # Expense, ExpenseCategory models
│   ├── views.py           # Expense views
│   └── urls.py            # Expense URLs
├── reports/               # Analytics & reporting
│   ├── views.py           # Report views
│   └── urls.py            # Report URLs
├── static/                # Static files (CSS, JS, images)
├── templates/             # HTML templates
└── media/                 # User uploaded files
```

## 🔧 Installation & Setup

### Prerequisites
- Python 3.10 or higher
- pip (Python package manager)
- Virtual environment (recommended)

### Step 1: Clone or Download

```bash
# Navigate to the project directory
cd inventory_saas
```

### Step 2: Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Environment Configuration

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=inventory_db
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432
```

### Step 5: Database Setup

```bash
# Create database tables
python manage.py makemigrations
python manage.py migrate

# Create super admin account
python manage.py createsuperuser
```

### Step 6: Create Default Roles

```bash
python manage.py shell
```

Then run:

```python
from accounts.models import Role

roles_data = [
    ('OWNER', Role.get_default_permissions('OWNER')),
    ('SALES_MANAGER', Role.get_default_permissions('SALES_MANAGER')),
    ('STOCK_MANAGER', Role.get_default_permissions('STOCK_MANAGER')),
    ('ACCOUNTANT', Role.get_default_permissions('ACCOUNTANT')),
    ('VIEWER', Role.get_default_permissions('VIEWER')),
]

for role_name, permissions in roles_data:
    Role.objects.get_or_create(
        name=role_name,
        defaults=permissions
    )

exit()
```

### Step 7: Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### Step 8: Run Development Server

```bash
python manage.py runserver
```

Visit: `http://127.0.0.1:8000`

## 👤 User Roles & Permissions

### Super Admin
- Platform owner
- Can view all businesses
- Can suspend/activate businesses
- Can view complaints
- Platform-wide analytics

### Business Owner
- Full access to their business
- Can add/remove users
- Can manage all modules
- Can configure business settings
- Can manage capital

### Sales Manager
- View and manage sales
- Create invoices
- View sales reports
- Cannot manage inventory or expenses

### Stock Manager
- Manage products
- Manage stock movements
- View inventory reports
- Cannot manage sales or expenses

### Accountant
- Manage expenses
- View financial reports
- Cannot manage inventory or sales

### Viewer
- Read-only access
- Can view all reports
- Cannot make any changes

## 🔒 Security Features

1. **Data Isolation**: Tenant middleware ensures complete data separation
2. **CSRF Protection**: Built-in Django CSRF protection
3. **XSS Prevention**: Template auto-escaping enabled
4. **SQL Injection Protection**: Django ORM parameterized queries
5. **Password Hashing**: Django's built-in password hashing
6. **Session Security**: Secure session cookies in production
7. **HTTPS Enforcement**: Configurable for production
8. **Permission Checks**: Role-based access control on all views

## 📊 Database Schema

### Core Tables

- **users**: Custom user model with business relationship
- **businesses**: Tenant/business data
- **roles**: Available roles in the system
- **user_roles**: User-role assignments
- **products**: Product catalog
- **categories**: Product categories
- **stock_movements**: All inventory transactions
- **sales**: Sales transactions
- **sale_items**: Individual items in sales
- **expenses**: Business expenses
- **expense_categories**: Expense categories
- **capital_transactions**: Capital tracking

## 🚀 Deployment to Production

### Recommended Stack
- **Web Server**: Nginx
- **Application Server**: Gunicorn
- **Database**: PostgreSQL
- **File Storage**: AWS S3 or similar
- **Platform**: AWS, DigitalOcean, Heroku, or similar

### Production Checklist

1. **Environment Variables**:
   - Set `DEBUG=False`
   - Configure `SECRET_KEY`
   - Set `ALLOWED_HOSTS`
   - Configure database credentials

2. **Database**:
   - Migrate to PostgreSQL
   - Regular backups
   - Connection pooling

3. **Static Files**:
   - Run `collectstatic`
   - Configure WhiteNoise or CDN

4. **Security**:
   - Enable HTTPS
   - Set secure cookie flags
   - Configure CORS properly
   - Enable HSTS

5. **Monitoring**:
   - Set up error logging
   - Configure monitoring (Sentry, etc.)
   - Database performance monitoring

### Sample Nginx Configuration

```nginx
server {
    listen 80;
    server_name yourdomain.com;
    
    location /static/ {
        alias /path/to/inventory_saas/staticfiles/;
    }
    
    location /media/ {
        alias /path/to/inventory_saas/media/;
    }
    
    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Sample Gunicorn Command

```bash
gunicorn inventory_system.wsgi:application \
    --bind 127.0.0.1:8000 \
    --workers 3 \
    --timeout 120
```

## 📝 API Endpoints

The system includes REST API endpoints for all major operations:

- `/api/products/` - Product CRUD operations
- `/api/sales/` - Sales management
- `/api/expenses/` - Expense tracking
- `/api/reports/` - Analytics data

## 🧪 Testing

```bash
# Run tests
python manage.py test

# Run specific app tests
python manage.py test accounts
python manage.py test inventory
```

## 📈 Future Enhancements

- [ ] Mobile apps (iOS/Android)
- [ ] Barcode scanning
- [ ] Email notifications
- [ ] SMS alerts
- [ ] Multi-warehouse support
- [ ] Batch/lot tracking
- [ ] Expiry date tracking
- [ ] Customer loyalty program
- [ ] Advanced analytics with charts
- [ ] Export to Excel/PDF
- [ ] Integration with accounting software
- [ ] Multi-currency support
- [ ] Subscription billing

## 🤝 Contributing

This is a production-ready template. Feel free to customize based on your needs.

## 📄 License

This project is open source and available for commercial use.

## 🆘 Support

For issues and questions, please refer to the documentation or create an issue.

## 👨‍💻 Developer Notes

### Adding New Features

1. Create models in the appropriate app
2. Run migrations
3. Create views with permission checks
4. Add URL patterns
5. Create templates
6. Update admin interface
7. Add tests

### Database Migrations

```bash
# Create migrations
python manage.py makemigrations

# Apply migrations
python manage.py migrate

# Show migrations
python manage.py showmigrations
```

### Admin Interface

Access Django admin at: `/admin/`

### Best Practices

1. Always check user permissions before data operations
2. Use transactions for complex operations
3. Log important actions
4. Validate all user inputs
5. Use Django's built-in security features
6. Keep dependencies updated
7. Regular database backups

## 📞 Contact

For commercial support, customization, or questions, contact the development team.

---

Built with ❤️ using Django
