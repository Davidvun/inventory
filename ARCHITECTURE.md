# System Architecture - Multi-Tenant Inventory Management System

## Overview

This document describes the architecture, design patterns, and technical decisions behind the Multi-Tenant Inventory Management System.

## Architecture Pattern

**Pattern:** Multi-Tenant SaaS with Shared Database, Shared Schema

### Why This Pattern?

1. **Cost Effective**: Single database for all tenants reduces infrastructure costs
2. **Easy Maintenance**: Single codebase and database schema to maintain
3. **Scalability**: Horizontal scaling by adding more application servers
4. **Data Isolation**: Enforced at application level through middleware

## System Components

### 1. Multi-Tenancy Layer

```
┌─────────────────────────────────────────────────────────┐
│                    Application Layer                     │
├─────────────────────────────────────────────────────────┤
│              Tenant Middleware (Data Filter)             │
├─────────────────────────────────────────────────────────┤
│                   Database Layer (Shared)                │
└─────────────────────────────────────────────────────────┘
```

**Key Components:**

- **TenantMiddleware**: Automatically filters all queries by business_id
- **Foreign Keys**: Every model has a `business` foreign key
- **Request Context**: Current tenant stored in `request.tenant`

### 2. Authentication & Authorization

```
User → Login → Session → Middleware → Permission Check → View
```

**User Types:**
- Super Admin (platform owner, no business)
- Business Owner (tenant owner, full access)
- Business Staff (tenant employees, role-based access)

**Permission System:**
- Django's built-in authentication
- Custom RBAC through Role and UserRole models
- Permission decorators on views

### 3. Data Models

#### Core Entity Relationships

```
Business (Tenant)
├── Users (1:N)
│   └── UserRoles (M:N with Roles)
├── Products (1:N)
│   ├── Category (N:1)
│   └── StockMovements (1:N)
├── Sales (1:N)
│   └── SaleItems (1:N)
├── Expenses (1:N)
│   └── ExpenseCategory (N:1)
└── Capital (1:N)
```

#### Model Design Principles

1. **Tenant Isolation**: Every model (except User and Role) has `business_id`
2. **Soft Deletes**: Use `is_active` flags instead of hard deletes
3. **Audit Trails**: `created_at`, `updated_at`, `created_by` fields
4. **Denormalization**: Store product names in sale items for historical accuracy

### 4. Security Architecture

#### Data Isolation Strategy

```python
# Middleware Level
request.tenant = user.business

# Model Level (QuerySet Filtering)
Product.objects.filter(business=request.tenant)

# View Level (Permission Check)
if not user.is_business_owner():
    check_permission()
```

#### Security Layers

1. **Authentication**: Django sessions with secure cookies
2. **Authorization**: Role-based access control (RBAC)
3. **Data Isolation**: Tenant middleware filtering
4. **Input Validation**: Django forms and model validators
5. **CSRF Protection**: Django's built-in CSRF tokens
6. **SQL Injection**: ORM parameterized queries
7. **XSS Prevention**: Template auto-escaping

### 5. Application Flow

#### User Registration Flow

```
User Fills Form → Validate Input → Create Business → Create User (Owner)
→ Assign Owner Role → Create Business Settings → Redirect to Login
```

#### Sale Transaction Flow

```
Create Sale → Add Sale Items → For Each Item:
    - Validate Stock
    - Calculate Subtotal
    - Create StockMovement (STOCK_OUT)
    - Update Product Quantity
→ Calculate Total → Save Sale → Generate Invoice
```

#### Stock Management Flow

```
Add Stock Movement → Validate Product → Update Product Quantity
→ Check Reorder Level → Create Alert (if needed) → Save Movement
```

## Database Schema

### Core Tables

#### users
- User authentication and profile
- Links to business (null for super admin)
- Stores user type and role information

#### businesses
- Tenant/business master table
- Stores business profile and settings
- Has owner reference (circular with users)

#### roles
- Defines available roles in the system
- Stores permission flags

#### user_roles
- Maps users to their roles
- Supports multiple roles per user
- Has active/inactive status

#### products
- Product catalog per business
- Includes pricing, stock, and metadata
- Links to categories

#### stock_movements
- Immutable audit log of all stock changes
- Records before/after quantities
- References the reason for movement

#### sales
- Sales transaction header
- Invoice number and totals
- Payment information

#### sale_items
- Line items in sales
- Denormalizes product info for history
- Links to both sale and product

#### expenses
- Business expense records
- Categorized spending
- Receipt attachments

## Design Patterns

### 1. Middleware Pattern

**Purpose**: Inject tenant context into every request

```python
class TenantMiddleware:
    def process_request(self, request):
        if request.user.is_authenticated:
            request.tenant = request.user.business
```

### 2. Factory Pattern

**Purpose**: Create complex objects with related data

```python
@classmethod
def generate_invoice_number(cls, business):
    # Generates unique invoice numbers per tenant
    pass
```

### 3. Strategy Pattern

**Purpose**: Different permission strategies for different roles

```python
def check_inventory_permission(user):
    if user.is_business_owner():
        return True
    return any(ur.role.can_manage_inventory 
               for ur in user.user_roles.filter(is_active=True))
```

### 4. Observer Pattern

**Purpose**: Auto-create alerts on low stock

```python
def save(self, *args, **kwargs):
    super().save(*args, **kwargs)
    if self.is_low_stock():
        StockAlert.objects.create(...)
```

## API Design

### RESTful Endpoints

```
GET    /api/products/           # List products
POST   /api/products/           # Create product
GET    /api/products/{id}/      # Get product
PUT    /api/products/{id}/      # Update product
DELETE /api/products/{id}/      # Delete product

GET    /api/sales/              # List sales
POST   /api/sales/              # Create sale
GET    /api/sales/{id}/         # Get sale

GET    /api/reports/dashboard/  # Dashboard data
GET    /api/reports/sales/      # Sales report
```

### API Authentication

- Session-based for web app
- Token-based for mobile/external apps (future)

## Performance Considerations

### Database Optimization

1. **Indexes**: 
   - All foreign keys indexed
   - Composite indexes on (business_id, frequently_queried_field)
   - Date fields for reporting

2. **Query Optimization**:
   - Use `select_related()` for foreign keys
   - Use `prefetch_related()` for reverse foreign keys
   - Avoid N+1 queries in loops

3. **Caching Strategy**:
   - Cache business settings
   - Cache user permissions
   - Cache dashboard statistics

### Scalability Strategy

1. **Horizontal Scaling**: Add more application servers
2. **Database Read Replicas**: For reporting queries
3. **CDN**: For static assets
4. **Queue System**: For background tasks (emails, reports)

## Deployment Architecture

### Production Setup

```
                    Load Balancer (Nginx)
                            |
        ┌───────────────────┼───────────────────┐
        │                   │                   │
    App Server 1       App Server 2       App Server 3
    (Gunicorn)         (Gunicorn)         (Gunicorn)
        │                   │                   │
        └───────────────────┼───────────────────┘
                            |
                    Database Server
                    (PostgreSQL)
                            |
                    Backup Server
```

### Infrastructure Components

1. **Web Server**: Nginx (reverse proxy, static files)
2. **Application Server**: Gunicorn (WSGI server)
3. **Database**: PostgreSQL (primary + replicas)
4. **Cache**: Redis (sessions, cache)
5. **Storage**: S3 (media files)
6. **Monitoring**: Sentry (errors), CloudWatch (metrics)

## Technology Stack

### Backend
- **Framework**: Django 4.2
- **Language**: Python 3.10+
- **Database**: PostgreSQL (production), SQLite (dev)
- **API**: Django REST Framework

### Frontend
- **Templates**: Django Templates
- **CSS**: Tailwind CSS
- **JavaScript**: Vanilla JS

### DevOps
- **Version Control**: Git
- **CI/CD**: GitHub Actions / GitLab CI
- **Containers**: Docker (optional)
- **Hosting**: AWS / DigitalOcean / Heroku

## Testing Strategy

### Unit Tests
- Model methods
- Business logic
- Calculations (profit, stock)

### Integration Tests
- API endpoints
- Multi-step workflows
- Permission checks

### Test Coverage
- Target: 80%+ coverage
- Focus on critical business logic

## Monitoring & Logging

### Application Logging
```python
import logging
logger = logging.getLogger(__name__)

logger.info(f"Sale created: {sale.invoice_number}")
logger.warning(f"Low stock: {product.name}")
logger.error(f"Payment failed: {error}")
```

### Metrics to Monitor
- Request response time
- Database query time
- Error rates
- User activity
- Stock levels
- Sales volume

## Future Enhancements

### Phase 2
- Mobile apps (iOS/Android)
- Advanced reporting with charts
- Export to Excel/PDF
- Email notifications

### Phase 3
- Multi-warehouse support
- Batch/lot tracking
- Barcode scanning
- POS hardware integration

### Phase 4
- Advanced analytics with ML
- Demand forecasting
- Integration marketplace
- Multi-currency support

## Code Quality Standards

### Python Style Guide
- Follow PEP 8
- Use type hints
- Write docstrings
- Max line length: 100 characters

### Django Best Practices
- Use ORM, avoid raw SQL
- Keep views thin, models fat
- Use Django's security features
- Regular dependency updates

### Git Workflow
- Feature branches
- Pull request reviews
- Semantic versioning
- Changelog maintenance

## Backup & Recovery

### Backup Strategy
- **Database**: Daily full backup + hourly incremental
- **Media Files**: Synced to S3
- **Code**: Version controlled in Git
- **Retention**: 30 days rolling

### Disaster Recovery
- **RTO** (Recovery Time Objective): 4 hours
- **RPO** (Recovery Point Objective): 1 hour
- Automated backup verification
- Regular restore testing

## Compliance & Data Privacy

### Data Protection
- GDPR compliant (optional feature)
- Data encryption at rest
- SSL/TLS for data in transit
- Regular security audits

### User Data
- Minimal data collection
- Clear privacy policy
- User data export capability
- Right to deletion

---

**Last Updated**: January 2026
**Version**: 1.0
