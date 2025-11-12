from django.contrib import admin
from .models import Product, ActivityLog

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'vendor', 'price', 'is_approved', 'created_at')
    list_filter = ('is_approved',)
    search_fields = ('name', 'vendor__username')

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'product', 'timestamp', 'description')
    list_filter = ('action', 'timestamp')
    search_fields = ('user__username', 'product__name', 'description')
