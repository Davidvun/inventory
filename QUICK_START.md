# Quick Start Guide - Get Running in 5 Minutes

This guide will get you up and running with the Multi-Tenant Inventory Management System as quickly as possible.

## Prerequisites

- Python 3.10+ installed
- Terminal/Command Prompt access
- 5 minutes of your time

## 5-Minute Setup

### 1. Open Terminal/Command Prompt

Navigate to the project directory:

```bash
cd inventory_saas
```

### 2. Create Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` in your prompt.

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs Django and all required packages.

### 4. Setup Database

```bash
python manage.py migrate
```

This creates all necessary database tables.

### 5. Run Setup Script

```bash
python setup.py
```

This creates:
- Required directories
- Default user roles (Owner, Sales Manager, etc.)

### 6. Create Your Admin Account

```bash
python manage.py createsuperuser
```

Enter:
- Email: your-email@example.com
- Password: (choose a strong password)

### 7. Start the Server

```bash
python manage.py runserver
```

### 8. Open Your Browser

Visit: **http://127.0.0.1:8000**

**Congratulations!** 🎉 Your inventory system is running!

## What to Do Next

### For Platform Owner (Super Admin)

1. Login at `/admin/` with your superuser credentials
2. View the admin dashboard
3. Monitor businesses on your platform

### For Business Owners

1. **Register Your Business**:
   - Click "Register" on the homepage
   - Fill in your business details
   - You'll be created as the Business Owner

2. **Configure Settings**:
   - Go to Settings
   - Set currency, tax rates, invoice settings

3. **Add Team Members**:
   - Go to Users → Add User
   - Assign roles (Sales Manager, Stock Manager, etc.)

4. **Add Products**:
   - Go to Inventory → Add Product
   - Enter product details, pricing, stock

5. **Start Selling**:
   - Go to Sales → New Sale
   - Add items and complete transaction

## Quick Feature Tour

### Dashboard
- View key metrics
- Sales summary
- Low stock alerts
- Quick actions

### Inventory Management
- **Products**: Manage your product catalog
- **Categories**: Organize products
- **Stock Movements**: Track all stock changes
- **Alerts**: Get notified of low stock

### Sales
- Create sales/invoices
- Multiple payment methods
- Customer information
- Automatic stock deduction

### Expenses
- Track business expenses
- Upload receipts
- Categorize spending
- View expense reports

### Reports
- Sales reports
- Profit & Loss
- Inventory valuation
- Top selling products

### Users
- Add team members
- Assign roles and permissions
- Manage access

## Common First Tasks

### Task 1: Add Your First Product

1. Go to **Inventory → Add Product**
2. Fill in:
   - Product Name: "iPhone 15 Pro"
   - SKU: "IPH15P-001"
   - Cost Price: 800
   - Selling Price: 1200
   - Quantity: 10
   - Reorder Level: 5
3. Click **Save**

### Task 2: Make Your First Sale

1. Go to **Sales → New Sale**
2. Add the product you just created
3. Enter quantity: 1
4. Select payment method: Cash
5. Click **Complete Sale**

The stock will automatically be deducted!

### Task 3: Add an Expense

1. Go to **Expenses → Add Expense**
2. Fill in:
   - Title: "Rent"
   - Amount: 500
   - Date: Today
   - Payment Method: Bank Transfer
3. Click **Save**

### Task 4: View Reports

1. Go to **Reports**
2. Select date range
3. View:
   - Total sales
   - Expenses
   - Profit
   - Top products

## User Roles Explained

### Owner
- **Full Access**: Everything
- **Can**: Manage all modules, add users, view all reports

### Sales Manager
- **Focus**: Sales and customer transactions
- **Can**: Create sales, view sales reports
- **Cannot**: Manage inventory or expenses

### Stock Manager
- **Focus**: Inventory and stock
- **Can**: Add/edit products, manage stock
- **Cannot**: Create sales or manage expenses

### Accountant
- **Focus**: Financial tracking
- **Can**: Manage expenses, view financial reports
- **Cannot**: Manage inventory or sales

### Viewer
- **Focus**: Monitoring and reporting
- **Can**: View all reports and data
- **Cannot**: Make any changes

## Tips for Success

### 1. Set Up Properly
- Configure your business settings first
- Add product categories before products
- Set realistic reorder levels

### 2. Train Your Team
- Show staff their specific sections
- Explain their role permissions
- Practice with test data first

### 3. Regular Updates
- Update inventory regularly
- Record all expenses promptly
- Review reports weekly

### 4. Use Reports
- Monitor daily sales
- Track best sellers
- Watch profit margins
- Check low stock alerts

### 5. Backup Regularly
- Export important data
- Take database backups
- Save receipts and documents

## Keyboard Shortcuts

- **Alt + H**: Go to Dashboard
- **Alt + I**: Go to Inventory
- **Alt + S**: Go to Sales
- **Alt + R**: Go to Reports
- **Ctrl + N**: New Product/Sale (context-dependent)

## Mobile Access

The system is mobile-responsive!

Access from your phone:
- Use the same URL
- All features work on mobile
- Great for on-the-go sales

## Need Help?

### Documentation
- **README.md**: Complete system overview
- **INSTALLATION_GUIDE.md**: Detailed setup instructions
- **ARCHITECTURE.md**: Technical details
- **DEPLOYMENT_GUIDE.md**: Production deployment

### Common Questions

**Q: Can multiple businesses use this?**  
A: Yes! Each business has completely isolated data.

**Q: How do I add more users?**  
A: Go to Users → Add User, then assign a role.

**Q: Can I export reports?**  
A: Yes, reports can be exported to Excel/PDF (feature depends on implementation).

**Q: Is my data secure?**  
A: Yes, data is isolated per business with role-based access control.

**Q: Can I use this for multiple stores?**  
A: Yes, you can create multiple business accounts.

## Quick Command Reference

```bash
# Start server
python manage.py runserver

# Create admin
python manage.py createsuperuser

# Run migrations
python manage.py migrate

# Create migrations (after model changes)
python manage.py makemigrations

# Collect static files
python manage.py collectstatic

# Run setup script
python setup.py

# Django shell (for debugging)
python manage.py shell
```

## Default Login Credentials

**Platform Super Admin:**
- Create during setup with `createsuperuser`
- Access at: `/admin/`

**Business Owners:**
- Register at: `/register/`
- Login at: `/login/`

## System Requirements

### Minimum
- Python 3.10+
- 2GB RAM
- 10GB disk space
- Any modern browser

### Recommended
- Python 3.11+
- 4GB RAM
- 20GB disk space
- Chrome, Firefox, Safari

## Browser Compatibility

✅ Chrome 90+  
✅ Firefox 88+  
✅ Safari 14+  
✅ Edge 90+  
⚠️ Internet Explorer not supported

## Getting Support

1. **Check Documentation**: Most answers are in the docs
2. **Review Code Comments**: Code is well-commented
3. **Check Logs**: Look at error messages
4. **Search Issues**: Check if others had similar problems

## Next Steps

Now that you're set up:

1. ✅ Complete business profile
2. ✅ Add all products
3. ✅ Train team members
4. ✅ Make test transactions
5. ✅ Review reports
6. ✅ Go live!

## Production Deployment

When ready for production:

1. Follow **DEPLOYMENT_GUIDE.md**
2. Use PostgreSQL database
3. Enable HTTPS
4. Set up backups
5. Configure monitoring

---

**Welcome to your new inventory management system!**

For detailed documentation, see README.md  
For technical details, see ARCHITECTURE.md  
For production setup, see DEPLOYMENT_GUIDE.md

Happy managing! 🚀
