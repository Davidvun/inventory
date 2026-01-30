"""
Businesses URLs
"""
from django.urls import path
from . import views

urlpatterns = [
    # Super Admin routes
    path('', views.business_list, name='business_list'),
    path('<int:business_id>/', views.business_detail, name='business_detail'),
    path('<int:business_id>/suspend/', views.suspend_business, name='suspend_business'),
    path('<int:business_id>/activate/', views.activate_business, name='activate_business'),
    
    # Business settings
    path('settings/', views.business_settings_view, name='business_settings'),
    
    # Capital management
    path('capital/', views.capital_list, name='capital_list'),
    path('capital/add/', views.add_capital, name='add_capital'),
    
    # Complaints
    path('complaints/', views.complaints_list, name='complaints_list'),
    path('complaints/submit/', views.submit_complaint, name='submit_complaint'),
]
