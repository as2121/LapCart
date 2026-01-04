# LaptopUser/admin.py
from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count, Sum
from .models import (
    UserProfile, Cart, CartItem, Order,
    OrderItem, OrderTracking, Wishlist, Address
)


class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'phone', 'city', 'state', 'is_customer', 'created_at')
    list_filter = ('is_customer', 'city', 'state', 'created_at')
    search_fields = ('user__username', 'user__email', 'phone', 'address')
    list_per_page = 20
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('user',)

    def get_queryset(self, request):
        # Only show customer profiles by default
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(is_customer=True)


class CartItemInline(admin.TabularInline):
    model = CartItem
    extra = 0
    readonly_fields = ('added_at', 'total_price')
    raw_id_fields = ('product',)


class CartAdmin(admin.ModelAdmin):
    list_display = ('user', 'total_items_display', 'total_price_display', 'created_at')
    list_filter = ('created_at',)
    search_fields = ('user__username', 'user__email')
    list_per_page = 20
    readonly_fields = ('created_at', 'updated_at')
    inlines = [CartItemInline]
    raw_id_fields = ('user',)

    def total_items_display(self, obj):
        return obj.total_items

    total_items_display.short_description = 'Items'

    def total_price_display(self, obj):
        return f"₹{obj.total_price}"

    total_price_display.short_description = 'Total'


class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ('total_price', 'product_name', 'product_image')
    fields = ('product', 'product_name', 'quantity', 'price', 'discount_price', 'total_price')
    raw_id_fields = ('product',)


class OrderTrackingInline(admin.TabularInline):
    model = OrderTracking
    extra = 0
    readonly_fields = ('created_at',)
    fields = ('status', 'description', 'location', 'created_at')


class OrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'customer_name', 'user', 'final_amount_display',
                    'payment_status_display', 'order_status_display', 'created_at')
    list_filter = ('order_status', 'payment_status', 'payment_mode', 'created_at')
    search_fields = ('order_id', 'customer_name', 'customer_email', 'customer_phone',
                     'user__username', 'user__email')
    list_per_page = 20
    readonly_fields = ('order_id', 'created_at', 'updated_at')
    inlines = [OrderItemInline, OrderTrackingInline]
    raw_id_fields = ('user',)
    fieldsets = (
        ('Order Information', {
            'fields': ('order_id', 'user', 'total_amount', 'discount_amount',
                       'tax_amount', 'shipping_charge', 'final_amount')
        }),
        ('Customer Details', {
            'fields': ('customer_name', 'customer_email', 'customer_phone',
                       'shipping_address', 'billing_address')
        }),
        ('Payment & Shipping', {
            'fields': ('payment_mode', 'payment_status', 'payment_id',
                       'order_status', 'tracking_id', 'courier_name')
        }),
        ('Additional Information', {
            'fields': ('notes', 'is_gst_invoice', 'gst_number'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

    def final_amount_display(self, obj):
        return f"₹{obj.final_amount}"

    final_amount_display.short_description = 'Total'

    def payment_status_display(self, obj):
        colors = {
            'pending': 'orange',
            'completed': 'green',
            'failed': 'red',
            'refunded': 'blue'
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            colors.get(obj.payment_status, 'black'),
            obj.get_payment_status_display()
        )

    payment_status_display.short_description = 'Payment'

    def order_status_display(self, obj):
        colors = {
            'pending': 'orange',
            'confirmed': 'blue',
            'processing': 'purple',
            'shipped': 'teal',
            'delivered': 'green',
            'cancelled': 'red',
            'refunded': 'gray'
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            colors.get(obj.order_status, 'black'),
            obj.get_order_status_display()
        )

    order_status_display.short_description = 'Status'


class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'product_name', 'quantity', 'price',
                    'discount_price', 'total_price')
    list_filter = ('order__created_at',)
    search_fields = ('order__order_id', 'product_name', 'product__name')
    list_per_page = 30
    readonly_fields = ('product_name', 'product_image', 'total_price')
    raw_id_fields = ('order', 'product')

    def order_id(self, obj):
        return obj.order.order_id

    order_id.short_description = 'Order ID'


class OrderTrackingAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'status', 'location', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('order__order_id', 'description', 'location')
    list_per_page = 30
    readonly_fields = ('created_at',)
    raw_id_fields = ('order',)

    def order_id(self, obj):
        return obj.order.order_id

    order_id.short_description = 'Order ID'


class WishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'product', 'added_at')
    list_filter = ('added_at',)
    search_fields = ('user__username', 'product__name')
    list_per_page = 30
    readonly_fields = ('added_at',)
    raw_id_fields = ('user', 'product')


class AddressAdmin(admin.ModelAdmin):
    list_display = ('user', 'name', 'phone', 'city', 'state', 'is_default', 'created_at')
    list_filter = ('city', 'state', 'is_default', 'created_at')
    search_fields = ('user__username', 'name', 'phone', 'city', 'state')
    list_per_page = 20
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('user',)


# Register all models
admin.site.register(UserProfile, UserProfileAdmin)
admin.site.register(Cart, CartAdmin)
admin.site.register(Order, OrderAdmin)
admin.site.register(OrderItem, OrderItemAdmin)
admin.site.register(OrderTracking, OrderTrackingAdmin)
admin.site.register(Wishlist, WishlistAdmin)
admin.site.register(Address, AddressAdmin)