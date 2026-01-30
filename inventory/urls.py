from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.products_list, name='products_list'),
    path('products/add/', views.add_product, name='add_product'),
    path('stock/', views.stock_movements_list, name='stock_movements'),
    path('stock/add/', views.add_stock, name='add_stock'),
]
