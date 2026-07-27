"""
URL patterns for the store app.
"""
from django.urls import path
from . import views

urlpatterns = [
    # Store frontend
    path('', views.home, name='home'),
    path('shop/', views.shop, name='shop'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('cart/', views.cart_view, name='cart'),
    path('cart/add/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/', views.update_cart_item, name='update_cart_item'),
    path('cart/remove/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),
    path('register/', views.register, name='register'),
    
    # Custom Admin Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    path('dashboard/products/', views.dashboard_products, name='dashboard_products'),
    path('dashboard/products/create/', views.dashboard_product_create, name='dashboard_product_create'),
    path('dashboard/products/<int:pk>/edit/', views.dashboard_product_edit, name='dashboard_product_edit'),
    path('dashboard/products/<int:pk>/delete/', views.dashboard_product_delete, name='dashboard_product_delete'),
    path('dashboard/products/<int:pk>/toggle/', views.dashboard_product_toggle_stock, name='dashboard_product_toggle_stock'),
    path('dashboard/products/<int:pk>/update-stock/', views.dashboard_product_update_stock, name='dashboard_product_update_stock'),
]