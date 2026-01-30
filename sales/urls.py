from django.urls import path
from . import views

urlpatterns = [
    path('', views.sales_list, name='sales_list'),
    path('add/', views.add_sale, name='add_sale'),
    path('<int:sale_id>/', views.sale_detail, name='sale_detail'),
]
