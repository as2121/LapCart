
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import logout, authenticate, login
from django.core.exceptions import PermissionDenied

from .models import *
from django.db.models import Sum, Count
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q, Count, Sum
from django.db.models.functions import TruncDate
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
import json
from django.shortcuts import render, get_object_or_404, redirect
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.contrib import messages
from django.urls import reverse
from django.db.models import Q
from .models import Product
from .forms import ProductForm
from .models import AdminOrder, AdminActivityLog, DeliveryAgent, DeliveryAssignment, Product
from LaptopUser.models import UserProfile,Order, OrderItem, OrderTracking
from django.contrib.auth.models import User



def superuser_required(view_func):
    @login_required(login_url='/admin-panel/login')
    def _wrapped_view(request, *args, **kwargs):
        if not request.user.is_superuser:
            raise PermissionDenied  # You can customize the response if needed
        return view_func(request, *args, **kwargs)
    return _wrapped_view


# views.py - Update your login_view
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.shortcuts import render, redirect
from LaptopUser.models import UserProfile


def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        user = authenticate(request, username=username, password=password)

        if user is not None:
            # Ensure profile exists before login
            UserProfile.objects.get_or_create(user=user)

            if user.is_superuser:
                login(request, user)
                messages.success(request, "LapCart Admin Login Successfully..!")

                # Check if coming from Django admin
                next_url = request.GET.get('next', '')
                if '/admin/' in next_url and not '/admin-panel/' in next_url:
                    return redirect('/admin/')  # Django admin
                return redirect('/admin-panel/dashboard')  # Your custom admin
            else:
                messages.error(request, "User Is Not Allow For Admin Login...!")
                return render(request, 'admin/admin_login.html')
        else:
            messages.error(request, "Invalid AdminName or Password..!")
            return render(request, 'admin/admin_login.html')

    template = 'admin/admin_login.html'
    context = {}
    return render(request, template, context)

@superuser_required
def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out..!')
    return redirect('/admin-panel/login')




# Product List View
@superuser_required
def product_list(request):
    # Get all active products
    products_list = Product.objects.filter(is_active=True).order_by('-created_at')

    # Search functionality
    query = request.GET.get('q')
    if query:
        products_list = products_list.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(processor__icontains=query) |
            Q(condition__icontains=query)
        )

    # Pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(products_list, 12)  # 12 products per page

    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    context = {
        'products': products,
        'query': query,
        'paginator': paginator,
    }
    return render(request, 'admin/product_list.html', context)


# Product Detail View
@superuser_required
def product_detail(request, i):


    # Get related products (same condition)
    related_products = Product.objects.get(id=i)

    context = {
        'product': related_products,
    }
    return render(request, 'admin/product_details.html', context)


# Create Product View
@superuser_required
def product_create(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" created successfully!')
            # Redirect to product list or detail page instead of empty string
            return redirect('/admin-panel/search')  # Or use 'admin_order_list' or any other valid URL name
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        form = ProductForm()

    context = {
        'form': form,
    }
    return render(request, 'admin/product_form.html', context)

# Update Product View
@superuser_required
def product_update(request, i):
    related_products = Product.objects.get(id=i)
    form = ProductForm(instance=related_products)

    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES,instance=related_products)
        if form.is_valid():
            print('a')
            product = form.save()
            messages.success(request, f'Product "{product.name}" update successfully!')
            return redirect('/admin-panel/search')
        else:
            print('hello')
            messages.error(request, 'Please correct the errors below.')



    context = {
        'form': form,

    }
    return render(request, 'admin/product_update.html', context)


# Delete Product View
@superuser_required
def product_delete(request, i):
    product = Product.objects.get(id=i)

    if request.method == 'POST':
        product_name = product.name
        product.delete()
        messages.success(request, f'Product "{product_name}" deleted successfully!')
        return redirect('/admin-panel/search')

    context = {
        'product': product,
    }
    return render(request, 'admin/product_confirm_delete.html', context)


# Search Product View
@superuser_required
def product_search(request):
    query = request.GET.get('q', '')
    products = Product.objects.filter(is_active=True)

    if query:
        products = products.filter(
            Q(name__icontains=query) |
            Q(description__icontains=query) |
            Q(processor__icontains=query) |
            Q(condition__icontains=query)
        )

    # Pagination
    page = request.GET.get('page', 1)
    paginator = Paginator(products.order_by('-created_at'), 12)

    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    context = {
        'products': products,
        'query': query,
        'is_search': True,
    }
    return render(request, 'admin/product_list.html', context)


# Featured Products View
@superuser_required
def featured_products(request):
    products_list = Product.objects.filter(is_featured=True, is_active=True).order_by('-created_at')

    page = request.GET.get('page', 1)
    paginator = Paginator(products_list, 12)

    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    context = {
        'products': products,
        'title': 'Featured Products',
    }
    return render(request, 'admin/product_list.html', context)


# Product by Condition View
@superuser_required
def products_by_condition(request, condition):
    condition_display = dict(Product.CONDITION_CHOICES).get(condition, condition)
    products_list = Product.objects.filter(condition=condition, is_active=True).order_by('-created_at')

    page = request.GET.get('page', 1)
    paginator = Paginator(products_list, 12)

    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    context = {
        'products': products,
        'title': f'{condition_display} Products',
        'condition': condition,
    }
    return render(request, 'admin/product_list.html', context)





@superuser_required
def admin_dashboard(request):
    """Admin dashboard with analytics"""
    # Date range for analytics (last 30 days)
    end_date = timezone.now()
    start_date = end_date - timedelta(days=30)

    # Order statistics
    total_orders = Order.objects.count()
    pending_orders = Order.objects.filter(order_status='pending').count()
    processing_orders = Order.objects.filter(order_status='processing').count()
    shipped_orders = Order.objects.filter(order_status='shipped').count()
    delivered_orders = Order.objects.filter(order_status='delivered').count()

    # Revenue statistics
    revenue_data = Order.objects.filter(
        created_at__range=[start_date, end_date],
        payment_status='completed'
    ).aggregate(
        total_revenue=Sum('final_amount'),
        avg_order_value=Sum('final_amount') / Count('id')
    )

    # Daily order count for chart
    daily_orders = Order.objects.filter(
        created_at__range=[start_date, end_date]
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        count=Count('id'),
        revenue=Sum('final_amount')
    ).order_by('date')

    # Recent orders
    recent_orders = Order.objects.select_related('user').prefetch_related('items').order_by('-created_at')[:10]

    # Top products
    top_products = OrderItem.objects.values(
        'product__name'
    ).annotate(
        total_sold=Sum('quantity'),
        total_revenue=Sum('total_price')
    ).order_by('-total_sold')[:5]

    context = {
        'total_orders': total_orders,
        'pending_orders': pending_orders,
        'processing_orders': processing_orders,
        'shipped_orders': shipped_orders,
        'delivered_orders': delivered_orders,
        'total_revenue': revenue_data['total_revenue'] or 0,
        'avg_order_value': revenue_data['avg_order_value'] or 0,
        'daily_orders': list(daily_orders),
        'recent_orders': recent_orders,
        'top_products': top_products,
        'start_date': start_date.date(),
        'end_date': end_date.date(),
    }
    return render(request, 'admin/dashboard.html', context)


@superuser_required
def order_list(request):
    """List all orders with filtering"""
    orders = Order.objects.select_related('user').prefetch_related('items').all()

    # Filtering
    status_filter = request.GET.get('status')
    payment_filter = request.GET.get('payment_status')
    date_from = request.GET.get('date_from')
    date_to = request.GET.get('date_to')
    search = request.GET.get('search')

    if status_filter:
        orders = orders.filter(order_status=status_filter)
    if payment_filter:
        orders = orders.filter(payment_status=payment_filter)
    if date_from:
        orders = orders.filter(created_at__date__gte=date_from)
    if date_to:
        orders = orders.filter(created_at__date__lte=date_to)
    if search:
        orders = orders.filter(
            Q(order_id__icontains=search) |
            Q(customer_name__icontains=search) |
            Q(customer_email__icontains=search) |
            Q(customer_phone__icontains=search)
        )

    # Sorting
    sort_by = request.GET.get('sort', '-created_at')
    orders = orders.order_by(sort_by)

    # Pagination
    paginator = Paginator(orders, 25)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'total_orders': orders.count(),
        'status_filter': status_filter,
        'payment_filter': payment_filter,
        'date_from': date_from,
        'date_to': date_to,
        'search': search,
        'sort_by': sort_by,
    }
    return render(request, 'admin/order_list.html', context)


@login_required

@superuser_required
def order_detail(request, order_id):
    """View and manage specific order"""
    order = get_object_or_404(Order.objects.select_related('user'), id=order_id)
    order_items = order.items.select_related('product').all()
    tracking_history = order.trackings.all().order_by('-created_at')

    # Get or create admin order
    admin_order, created = AdminOrder.objects.get_or_create(order=order)

    # Get delivery assignment if exists
    delivery_assignment = DeliveryAssignment.objects.filter(order=order).first()

    # Get order notes
    admin_notes = AdminActivityLog.objects.filter(order=order, action='note_added').order_by('-created_at')

    context = {
        'order': order,
        'order_items': order_items,
        'tracking_history': tracking_history,
        'admin_order': admin_order,
        'delivery_assignment': delivery_assignment,
        'admin_notes': admin_notes,
        'status_choices': Order.ORDER_STATUS_CHOICES,
        'payment_status_choices': Order.PAYMENT_STATUS_CHOICES,
    }
    return render(request, 'admin/order_detail.html', context)



@superuser_required
def update_order_status(request, order_id):
    """Update order status"""
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        new_status = request.POST.get('status')
        notes = request.POST.get('notes', '')

        if new_status and new_status != order.order_status:
            old_status = order.order_status
            order.order_status = new_status
            order.save()

            # Create tracking record
            OrderTracking.objects.create(
                order=order,
                status=new_status,
                description=f'Status changed from {old_status} to {new_status}. {notes}',
                location='Admin Panel'
            )

            # Log admin activity
            AdminActivityLog.objects.create(
                admin=request.user,
                action='status_changed',
                order=order,
                details=f'Changed status from {old_status} to {new_status}. Notes: {notes}',
                ip_address=request.META.get('REMOTE_ADDR')
            )

            messages.success(request, f'Order status updated to {new_status}')
        else:
            messages.warning(request, 'No status change made')

    return redirect('admin_order_detail', order_id=order_id)



@superuser_required
def update_payment_status(request, order_id):
    """Update payment status"""
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        new_status = request.POST.get('payment_status')
        payment_id = request.POST.get('payment_id', '')
        notes = request.POST.get('notes', '')

        if new_status and new_status != order.payment_status:
            old_status = order.payment_status
            order.payment_status = new_status
            if payment_id:
                order.payment_id = payment_id
            order.save()

            # Log admin activity
            AdminActivityLog.objects.create(
                admin=request.user,
                action='payment_updated',
                order=order,
                details=f'Payment status changed from {old_status} to {new_status}. Payment ID: {payment_id}. Notes: {notes}',
                ip_address=request.META.get('REMOTE_ADDR')
            )

            messages.success(request, f'Payment status updated to {new_status}')
        else:
            messages.warning(request, 'No payment status change made')

    return redirect('admin_order_detail', order_id=order_id)



@superuser_required
def add_order_note(request, order_id):
    """Add internal note to order"""
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        note = request.POST.get('note', '').strip()

        if note:
            # Update admin order notes
            admin_order, created = AdminOrder.objects.get_or_create(order=order)
            if admin_order.internal_notes:
                admin_order.internal_notes += f"\n{timezone.now().strftime('%Y-%m-%d %H:%M')}: {note}"
            else:
                admin_order.internal_notes = f"{timezone.now().strftime('%Y-%m-%d %H:%M')}: {note}"
            admin_order.save()

            # Log activity
            AdminActivityLog.objects.create(
                admin=request.user,
                action='note_added',
                order=order,
                details=f'Added note: {note}',
                ip_address=request.META.get('REMOTE_ADDR')
            )

            messages.success(request, 'Note added successfully')
        else:
            messages.error(request, 'Note cannot be empty')

    return redirect('admin_order_detail', order_id=order_id)



@superuser_required
def update_admin_order(request, order_id):
    """Update admin-specific order fields"""
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        admin_order, created = AdminOrder.objects.get_or_create(order=order)

        admin_order.priority = request.POST.get('priority', 1)
        admin_order.estimated_pickup_time = request.POST.get('estimated_pickup_time') or None
        admin_order.estimated_delivery_time = request.POST.get('estimated_delivery_time') or None

        assigned_to_id = request.POST.get('assigned_to')
        if assigned_to_id:
            try:
                admin_order.assigned_to = User.objects.get(id=assigned_to_id)
            except User.DoesNotExist:
                admin_order.assigned_to = None

        admin_order.save()

        # Log activity
        AdminActivityLog.objects.create(
            admin=request.user,
            action='order_updated',
            order=order,
            details='Updated admin order details',
            ip_address=request.META.get('REMOTE_ADDR')
        )

        messages.success(request, 'Order updated successfully')

    return redirect('admin_order_detail', order_id=order_id)





@superuser_required
def assign_delivery(request, order_id):
    """Assign order to delivery agent"""
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        agent_id = request.POST.get('agent_id')

        if agent_id:
            try:
                agent = DeliveryAgent.objects.get(id=agent_id, is_active=True)

                # Check if already assigned
                existing = DeliveryAssignment.objects.filter(order=order).first()
                if existing:
                    existing.agent = agent
                    existing.assigned_by = request.user
                    existing.save()
                else:
                    DeliveryAssignment.objects.create(
                        order=order,
                        agent=agent,
                        assigned_by=request.user
                    )

                # Update order status to processing if still pending
                if order.order_status == 'pending':
                    order.order_status = 'processing'
                    order.save()

                    OrderTracking.objects.create(
                        order=order,
                        status='Processing',
                        description=f'Assigned to delivery agent: {agent.name}',
                        location='Admin Panel'
                    )

                # Log activity
                AdminActivityLog.objects.create(
                    admin=request.user,
                    action='assigned',
                    order=order,
                    details=f'Assigned to delivery agent: {agent.name}',
                    ip_address=request.META.get('REMOTE_ADDR')
                )

                messages.success(request, f'Order assigned to {agent.name}')

            except DeliveryAgent.DoesNotExist:
                messages.error(request, 'Invalid delivery agent')
        else:
            messages.error(request, 'Please select a delivery agent')

    return redirect('admin_order_detail', order_id=order_id)



@superuser_required
def mark_as_delivered(request, order_id):
    """Mark order as delivered"""
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        delivery_notes = request.POST.get('delivery_notes', '')

        # Update order status
        order.order_status = 'delivered'
        order.save()

        # Update admin order
        admin_order, created = AdminOrder.objects.get_or_create(order=order)
        admin_order.actual_delivery_time = timezone.now()
        admin_order.delivery_confirmed_by = request.user
        admin_order.save()

        # Update delivery assignment
        delivery_assignment = DeliveryAssignment.objects.filter(order=order).first()
        if delivery_assignment:
            delivery_assignment.delivered_at = timezone.now()
            delivery_assignment.save()

            # Update agent stats
            agent = delivery_assignment.agent
            agent.total_deliveries += 1
            agent.successful_deliveries += 1
            agent.save()

        # Create tracking record
        OrderTracking.objects.create(
            order=order,
            status='Delivered',
            description=f'Order delivered. Notes: {delivery_notes}',
            location='Customer Location'
        )

        # Log activity
        AdminActivityLog.objects.create(
            admin=request.user,
            action='order_updated',
            order=order,
            details='Marked order as delivered',
            ip_address=request.META.get('REMOTE_ADDR')
        )

        messages.success(request, 'Order marked as delivered')

    return redirect('admin_order_detail', order_id=order_id)


@superuser_required
def cancel_order_admin(request, order_id):
    """Cancel order from admin panel"""
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id)
        reason = request.POST.get('reason', '')

        # Update order status
        old_status = order.order_status
        order.order_status = 'cancelled'
        order.cancellation_reason = reason
        order.cancelled_by = 'admin'
        order.cancelled_at = timezone.now()
        order.save()

        # Restore stock
        for item in order.items.all():
            product = item.product
            product.stock += item.quantity
            product.save()

        # Create tracking record
        OrderTracking.objects.create(
            order=order,
            status='Cancelled',
            description=f'Order cancelled by admin. Reason: {reason}',
            location='Admin Panel'
        )

        # Log activity
        AdminActivityLog.objects.create(
            admin=request.user,
            action='status_changed',
            order=order,
            details=f'Cancelled order (was {old_status}). Reason: {reason}',
            ip_address=request.META.get('REMOTE_ADDR')
        )

        messages.success(request, 'Order cancelled successfully')

    return redirect('admin_order_detail', order_id=order_id)



@superuser_required
def manage_delivery_agents(request):
    """Manage delivery agents"""
    agents = DeliveryAgent.objects.all().order_by('-is_active', 'name')

    if request.method == 'POST':
        # Add new agent
        name = request.POST.get('name')
        phone = request.POST.get('phone')
        email = request.POST.get('email')
        vehicle_number = request.POST.get('vehicle_number')
        vehicle_type = request.POST.get('vehicle_type')

        if name and phone:
            DeliveryAgent.objects.create(
                name=name,
                phone=phone,
                email=email,
                vehicle_number=vehicle_number,
                vehicle_type=vehicle_type,
                is_active=True
            )
            messages.success(request, 'Delivery agent added successfully')
        else:
            messages.error(request, 'Name and phone are required')

        return redirect('admin_manage_delivery_agents')

    context = {
        'agents': agents,
    }
    return render(request, 'admin/manage_delivery_agents.html', context)



@superuser_required
def toggle_agent_status(request, agent_id):
    """Activate/Deactivate delivery agent"""
    agent = get_object_or_404(DeliveryAgent, id=agent_id)
    agent.is_active = not agent.is_active
    agent.save()

    status = 'activated' if agent.is_active else 'deactivated'
    messages.success(request, f'Delivery agent {status} successfully')

    return redirect('admin_manage_delivery_agents')



@superuser_required
def customer_list(request):
    """List all customers"""
    # Get users with orders
    customers = User.objects.filter(
        orders__isnull=False
    ).distinct().annotate(
        order_count=Count('orders'),
        total_spent=Sum('orders__final_amount')
    ).order_by('-date_joined')

    # Search filter
    search = request.GET.get('search')
    if search:
        customers = customers.filter(
            Q(username__icontains=search) |
            Q(email__icontains=search) |
            Q(first_name__icontains=search) |
            Q(last_name__icontains=search)
        )

    # Pagination
    paginator = Paginator(customers, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    context = {
        'page_obj': page_obj,
        'search': search,
    }
    return render(request, 'admin/customer_list.html', context)



@superuser_required
def customer_detail(request, user_id):
    """View customer details and orders"""
    customer = get_object_or_404(User, id=user_id)
    user_profile, created = UserProfile.objects.get_or_create(user=customer)

    # Get customer orders
    orders = Order.objects.filter(user=customer).order_by('-created_at')

    # Get statistics
    total_orders = orders.count()
    total_spent = orders.aggregate(total=Sum('final_amount'))['total'] or 0
    avg_order_value = total_spent / total_orders if total_orders > 0 else 0

    context = {
        'customer': customer,
        'user_profile': user_profile,
        'orders': orders[:10],  # Recent 10 orders
        'total_orders': total_orders,
        'total_spent': total_spent,
        'avg_order_value': avg_order_value,
    }
    return render(request, 'admin/customer_details.html', context)



@superuser_required
def reports(request):
    """Generate reports"""
    # Date range
    date_from = request.GET.get('date_from', (timezone.now() - timedelta(days=30)).strftime('%Y-%m-%d'))
    date_to = request.GET.get('date_to', timezone.now().strftime('%Y-%m-%d'))

    try:
        start_date = datetime.strptime(date_from, '%Y-%m-%d')
        end_date = datetime.strptime(date_to, '%Y-%m-%d')
    except:
        start_date = timezone.now() - timedelta(days=30)
        end_date = timezone.now()

    # Sales report
    sales_report = Order.objects.filter(
        created_at__date__range=[start_date.date(), end_date.date()],
        payment_status='completed'
    ).annotate(
        date=TruncDate('created_at')
    ).values('date').annotate(
        order_count=Count('id'),
        total_revenue=Sum('final_amount'),
        avg_order_value=Sum('final_amount') / Count('id')
    ).order_by('date')

    # Top products
    top_products = OrderItem.objects.filter(
        order__created_at__date__range=[start_date.date(), end_date.date()]
    ).values(
        'product__name'
    ).annotate(
        quantity_sold=Sum('quantity'),
        revenue=Sum('total_price')
    ).order_by('-quantity_sold')[:10]

    # Payment methods
    payment_methods = Order.objects.filter(
        created_at__date__range=[start_date.date(), end_date.date()]
    ).values('payment_mode').annotate(
        count=Count('id'),
        amount=Sum('final_amount')
    ).order_by('-count')

    context = {
        'sales_report': list(sales_report),
        'top_products': top_products,
        'payment_methods': payment_methods,
        'date_from': start_date.strftime('%Y-%m-%d'),
        'date_to': end_date.strftime('%Y-%m-%d'),
        'total_revenue': sum(item['total_revenue'] for item in sales_report),
        'total_orders': sum(item['order_count'] for item in sales_report),
    }
    return render(request, 'admin/reports.html', context)




# AJAX endpoints

@superuser_required
def get_product_details(request):
    """AJAX endpoint to get product details"""
    if request.method == 'GET' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        product_id = request.GET.get('product_id')

        try:
            product = Product.objects.get(id=product_id, is_active=True)
            return JsonResponse({
                'success': True,
                'product': {
                    'id': product.id,
                    'name': product.name,
                    'price': float(product.price),
                    'discount_price': float(product.discount_price) if product.discount_price else None,
                    'stock': product.stock,
                    'image_url': product.image.url if product.image else '',
                }
            })
        except Product.DoesNotExist:
            return JsonResponse({
                'success': False,
                'message': 'Product not found'
            })

    return JsonResponse({'success': False, 'message': 'Invalid request'})



@superuser_required
def update_order_ajax(request, order_id):
    """AJAX endpoint for quick order updates"""
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            data = json.loads(request.body)
            order = get_object_or_404(Order, id=order_id)

            field = data.get('field')
            value = data.get('value')

            if field == 'priority' and value in ['1', '2', '3']:
                admin_order, created = AdminOrder.objects.get_or_create(order=order)
                admin_order.priority = int(value)
                admin_order.save()

            elif field == 'notes':
                admin_order, created = AdminOrder.objects.get_or_create(order=order)
                if admin_order.internal_notes:
                    admin_order.internal_notes += f"\n{timezone.now().strftime('%Y-%m-%d %H:%M')}: {value}"
                else:
                    admin_order.internal_notes = f"{timezone.now().strftime('%Y-%m-%d %H:%M')}: {value}"
                admin_order.save()

                AdminActivityLog.objects.create(
                    admin=request.user,
                    action='note_added',
                    order=order,
                    details=f'Added note via AJAX: {value[:50]}...',
                    ip_address=request.META.get('REMOTE_ADDR')
                )

            return JsonResponse({'success': True})

        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})

    return JsonResponse({'success': False, 'message': 'Invalid request'})



@superuser_required
def add_tracking_update(request, order_id):
    """Add tracking update via AJAX"""
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            data = json.loads(request.body)
            order = get_object_or_404(Order, id=order_id)

            tracking = OrderTracking.objects.create(
                order=order,
                status=data.get('status'),
                description=data.get('description'),
                location=data.get('location', '')
            )

            return JsonResponse({
                'success': True,
                'tracking': {
                    'id': tracking.id,
                    'status': tracking.status,
                    'description': tracking.description,
                    'location': tracking.location,
                    'created_at': tracking.created_at.strftime('%d %b %Y, %I:%M %p')
                }
            })
        except Exception as e:
            return JsonResponse({'success': False, 'message': str(e)})

    return JsonResponse({'success': False, 'message': 'Invalid request'})




