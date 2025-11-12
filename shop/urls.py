from django.urls import path
from . import views

urlpatterns = [
    path("", views.shop_home, name="shop_home"),
    path('products/', views.product_list, name='product_list'),
    path('product/<int:pk>/', views.product_detail, name='product_detail'),
    path('vendor/products/', views.vendor_products, name='vendor_products'),
    path('vendor/products/create/', views.create_product, name='create_product'),
    path('vendor/products/<int:pk>/edit/', views.edit_product, name='edit_product'),
    path('vendor/products/<int:pk>/delete/', views.delete_product, name='delete_product'),
    path('admin/approvals/', views.admin_approvals, name='admin_approvals'),
    path('admin/approve/<int:pk>/', views.approve_product, name='approve_product'),
    path('admin/reject/<int:pk>/', views.reject_product, name='reject_product'),
    path('add/', views.add_product, name='add_product'),
]
