from django.contrib import admin
from django.utils.html import format_html
from .models import Category, MenuItem, Order, OrderItem


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['id', 'name']


@admin.register(MenuItem)
class MenuItemAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'category', 'price', 'is_available']
    list_filter = ['category', 'is_available']
    search_fields = ['name']


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0


@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'customer',
        'full_name',
        'payment_method',
        'payment_status',
        'status',
        'created_at',
    ]

    list_filter = ['payment_method', 'payment_status', 'status']
    search_fields = ['full_name', 'phone']
    inlines = [OrderItemInline]
    readonly_fields = ['slip_preview']

    def slip_preview(self, obj):
        if obj.slip_image:
            return format_html('<img src="{}" width="200" />', obj.slip_image.url)
        return '-'

    slip_preview.short_description = 'Slip Image'