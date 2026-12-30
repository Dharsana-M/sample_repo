from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('dashboard/', views.dashboard, name='dashboard'),

    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('vendor-dashboard/', views.vendor_dashboard, name='vendor_dashboard'),
    path('customer-dashboard/', views.customer_dashboard, name='customer_dashboard'),

    path('add-product/', views.add_product, name='add_product'),

    path('buy/<int:product_id>/', views.buy_product, name='buy_product'),

    path('payment-success/', views.payment_success, name='payment_success'),
    path('payment-cancel/', views.payment_cancel, name='payment_cancel'),
]