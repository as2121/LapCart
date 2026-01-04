# LaptopAdmin/admin.py
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.models import User
from django.utils.html import format_html
from django.urls import reverse
from django.db.models import Count, Sum, F
from .models import (
    Product, AdminOrder, AdminActivityLog,
    DeliveryAgent, DeliveryAssignment
)


# Custom User Admin to handle userprofile issue
class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'is_superuser', 'date_joined')
    list_filter = ('is_staff', 'is_superuser', 'is_active', 'date_joined')

    # Remove userprofile from fieldsets to avoid errors
    fieldsets = (
        (None, {'fields': ('username', 'password')}),
        ('Personal info', {'fields': ('first_name', 'last_name', 'email')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )


# Unregister default User admin and register custom one
admin.site.unregister(User)
admin.site.register(User, CustomUserAdmin)


class ProductAdmin(admin.ModelAdmin):
    list_display = ('name', 'display_image', 'price', 'discount_price', 'stock',
                    'condition', 'is_featured', 'is_active', 'created_at')
    list_filter = ('condition', 'is_featured', 'is_active', 'created_at')
    search_fields = ('name', 'processor', 'ram', 'storage', 'description')
    list_editable = ('price', 'discount_price', 'stock', 'is_featured', 'is_active')
    list_per_page = 20
    readonly_fields = ('created_at', 'updated_at', 'deleted_at')
    fieldsets = (
        ('Basic Information', {
            'fields': ('name', 'image', 'description', 'price', 'discount_price', 'stock')
        }),
        ('Specifications', {
            'fields': ('condition', 'processor', 'ram', 'storage', 'display',
                       'graphics', 'battery', 'weight')
        }),
        ('Flags', {
            'fields': ('is_featured', 'is_active', 'is_deleted')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at', 'deleted_at'),
            'classes': ('collapse',)
        })
    )

    def display_image(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="50" height="50" />', obj.image.url)
        return "No Image"

    display_image.short_description = 'Image'

    def get_queryset(self, request):
        # Show non-deleted products by default
        qs = super().get_queryset(request)
        if request.user.is_superuser:
            return qs
        return qs.filter(is_deleted=False)

    def delete_model(self, request, obj):
        # Soft delete instead of actual delete
        obj.is_active = False
        obj.is_deleted = True
        obj.save()

    def delete_queryset(self, request, queryset):
        # Soft delete for bulk actions
        queryset.update(is_active=False, is_deleted=True)


class AdminOrderAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'customer_name', 'total_amount', 'order_status',
                    'priority_display', 'assigned_to', 'created_at')
    list_filter = ('order__order_status', 'priority', 'created_at', 'assigned_to')
    search_fields = ('order__order_id', 'order__customer_name', 'order__customer_email')
    list_per_page = 20
    readonly_fields = ('created_at', 'updated_at')
    raw_id_fields = ('order', 'assigned_to', 'delivery_confirmed_by')

    def order_id(self, obj):
        return obj.order.order_id

    order_id.short_description = 'Order ID'
    order_id.admin_order_field = 'order__order_id'

    def customer_name(self, obj):
        return obj.order.customer_name

    customer_name.short_description = 'Customer'

    def total_amount(self, obj):
        return f"₹{obj.order.final_amount}"

    total_amount.short_description = 'Total'

    def order_status(self, obj):
        return obj.order.get_order_status_display()

    order_status.short_description = 'Status'

    def priority_display(self, obj):
        colors = {
            1: 'green',
            2: 'orange',
            3: 'red'
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            colors.get(obj.priority, 'black'),
            obj.get_priority_display()
        )

    priority_display.short_description = 'Priority'


class DeliveryAgentAdmin(admin.ModelAdmin):
    list_display = ('name', 'phone', 'email', 'vehicle_type', 'is_active',
                    'total_deliveries', 'successful_deliveries', 'rating', 'performance')
    list_filter = ('is_active', 'vehicle_type', 'created_at')
    search_fields = ('name', 'phone', 'email', 'vehicle_number')
    list_editable = ('is_active',)
    list_per_page = 20
    readonly_fields = ('created_at', 'total_deliveries', 'successful_deliveries', 'rating')

    def performance(self, obj):
        if obj.total_deliveries > 0:
            percentage = (obj.successful_deliveries / obj.total_deliveries) * 100
            return f"{percentage:.1f}%"
        return "N/A"

    performance.short_description = 'Success Rate'


class DeliveryAssignmentAdmin(admin.ModelAdmin):
    list_display = ('order_id', 'agent_name', 'assigned_by', 'assigned_at',
                    'delivered_at', 'status', 'customer_rating')
    list_filter = ('assigned_at', 'delivered_at', 'customer_rating')
    search_fields = ('order__order_id', 'agent__name', 'assigned_by__username')
    list_per_page = 20
    readonly_fields = ('assigned_at',)
    raw_id_fields = ('order', 'agent', 'assigned_by')

    def order_id(self, obj):
        return obj.order.order_id

    order_id.short_description = 'Order ID'

    def agent_name(self, obj):
        return obj.agent.name

    agent_name.short_description = 'Agent'

    def status(self, obj):
        if obj.delivered_at:
            return format_html('<span style="color: green;">✓ Delivered</span>')
        return format_html('<span style="color: orange;">In Progress</span>')

    status.short_description = 'Status'


class AdminActivityLogAdmin(admin.ModelAdmin):
    list_display = ('admin', 'action_display', 'order_id', 'ip_address', 'created_at')
    list_filter = ('action', 'created_at', 'admin')
    search_fields = ('admin__username', 'details', 'order__order_id')
    list_per_page = 30
    readonly_fields = ('created_at', 'admin', 'action', 'order', 'details', 'ip_address')

    def action_display(self, obj):
        colors = {
            'order_created': 'green',
            'order_updated': 'blue',
            'status_changed': 'orange',
            'payment_updated': 'purple',
            'note_added': 'gray',
            'assigned': 'teal'
        }
        return format_html(
            '<span style="color: {};">{}</span>',
            colors.get(obj.action, 'black'),
            obj.get_action_display()
        )

    action_display.short_description = 'Action'

    def order_id(self, obj):
        if obj.order:
            return obj.order.order_id
        return "N/A"

    order_id.short_description = 'Order ID'


# Register all models
admin.site.register(Product, ProductAdmin)
admin.site.register(AdminOrder, AdminOrderAdmin)
admin.site.register(DeliveryAgent, DeliveryAgentAdmin)
admin.site.register(DeliveryAssignment, DeliveryAssignmentAdmin)
admin.site.register(AdminActivityLog, AdminActivityLogAdmin)