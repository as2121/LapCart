# LaptopAdmin/models.py
from django.db import models
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.urls import reverse


class Product(models.Model):
    CONDITION_CHOICES = [
        ('new', 'New'),
        ('refurbished', 'Refurbished'),
        ('used', 'Used'),
    ]

    name = models.CharField(max_length=200)
    image = models.ImageField(upload_to='products/')
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stock = models.IntegerField(default=0)
    condition = models.CharField(max_length=20, choices=CONDITION_CHOICES, default='new')
    processor = models.CharField(max_length=100)
    ram = models.CharField(max_length=50)
    storage = models.CharField(max_length=100)
    display = models.CharField(max_length=100)
    graphics = models.CharField(max_length=100, blank=True)
    battery = models.CharField(max_length=50, blank=True)
    weight = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    # Soft delete fields
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return self.name

    def get_discount_percentage(self):
        if self.discount_price and self.price:
            discount = ((self.price - self.discount_price) / self.price) * 100
            return round(discount, 2)
        return 0

    class Meta:
        ordering = ['-created_at']


class AdminOrder(models.Model):
    """Extended order model for admin panel"""
    PRIORITY_CHOICES = [
        (1, 'Normal'),
        (2, 'High'),
        (3, 'Urgent')
    ]

    order = models.OneToOneField('LaptopUser.Order', on_delete=models.CASCADE, related_name='admin_order')
    internal_notes = models.TextField(blank=True, null=True)
    priority = models.IntegerField(default=1, choices=PRIORITY_CHOICES)
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL,
                                    null=True, blank=True, related_name='assigned_orders')
    estimated_pickup_time = models.DateTimeField(null=True, blank=True)
    estimated_delivery_time = models.DateTimeField(null=True, blank=True)
    actual_delivery_time = models.DateTimeField(null=True, blank=True)
    delivery_confirmed_by = models.ForeignKey(User, on_delete=models.SET_NULL,
                                              null=True, blank=True, related_name='confirmed_deliveries')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Admin Order - {self.order.order_id}"

    class Meta:
        ordering = ['-priority', '-order__created_at']


class AdminActivityLog(models.Model):
    """Track admin activities"""
    ACTION_CHOICES = [
        ('order_created', 'Order Created'),
        ('order_updated', 'Order Updated'),
        ('status_changed', 'Status Changed'),
        ('payment_updated', 'Payment Updated'),
        ('note_added', 'Note Added'),
        ('assigned', 'Order Assigned'),
    ]

    admin = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=50, choices=ACTION_CHOICES)
    order = models.ForeignKey('LaptopUser.Order', on_delete=models.CASCADE, null=True, blank=True)
    details = models.TextField()
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.admin.username} - {self.action} - {self.created_at}"

    class Meta:
        ordering = ['-created_at']


class DeliveryAgent(models.Model):
    """Delivery agent/partner management"""
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15)
    email = models.EmailField(blank=True, null=True)
    vehicle_number = models.CharField(max_length=20, blank=True, null=True)
    vehicle_type = models.CharField(max_length=50, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    total_deliveries = models.IntegerField(default=0)
    successful_deliveries = models.IntegerField(default=0)
    rating = models.DecimalField(max_digits=3, decimal_places=2, default=5.00)
    assigned_orders = models.ManyToManyField('LaptopUser.Order', through='DeliveryAssignment', blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class DeliveryAssignment(models.Model):
    """Track delivery assignments"""
    RATING_CHOICES = [
        (1, '1 Star'),
        (2, '2 Stars'),
        (3, '3 Stars'),
        (4, '4 Stars'),
        (5, '5 Stars')
    ]

    order = models.ForeignKey('LaptopUser.Order', on_delete=models.CASCADE)
    agent = models.ForeignKey(DeliveryAgent, on_delete=models.CASCADE)
    assigned_by = models.ForeignKey(User, on_delete=models.CASCADE)
    assigned_at = models.DateTimeField(auto_now_add=True)
    delivered_at = models.DateTimeField(null=True, blank=True)
    delivery_proof = models.ImageField(upload_to='delivery_proofs/', null=True, blank=True)
    customer_feedback = models.TextField(blank=True, null=True)
    customer_rating = models.IntegerField(null=True, blank=True, choices=RATING_CHOICES)

    def __str__(self):
        return f"{self.agent.name} - {self.order.order_id}"

    class Meta:
        ordering = ['-assigned_at']