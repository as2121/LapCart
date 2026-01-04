import uuid

from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.db.models import Q
from decimal import Decimal
import json
from LaptopAdmin.models import Product
from .models import UserProfile, Cart, CartItem, Order, OrderItem, OrderTracking, Wishlist


def register_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        password = request.POST.get('password')
        confirm_password = request.POST.get('confirm_password')

        # Validation
        if not username or not email or not password:
            messages.error(request, 'Please fill all required fields')
            return redirect('register')

        if password != confirm_password:
            messages.error(request, 'Passwords do not match')
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, 'Username already exists')
            return redirect('register')

        if User.objects.filter(email=email).exists():
            messages.error(request, 'Email already registered')
            return redirect('register')

        # Create user
        try:
            user = User.objects.create_user(username=username, email=email, password=password)
            user.save()
            messages.success(request, 'Registration successful! Please login.')
            return redirect('login')
        except:
            messages.error(request, 'Error creating account')
            return redirect('register')

    return render(request, 'user/register.html')


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {username}!')
            return redirect('/products')
        else:
            messages.error(request, 'Invalid username or password')
            return redirect('/login')

    return render(request, 'user/login.html')


def logout_view(request):
    logout(request)
    messages.success(request, 'You have been logged out')
    return redirect('login')


@login_required(login_url='/login')
def profile_view(request):
    return render(request, 'user/profile.html')




@login_required(login_url='/login')
def product_list(request):
    products = Product.objects.filter(is_active=True)
    context = {
        'products': products,
    }
    return render(request, 'user/product_list.html', context)

@login_required(login_url='/login')
def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id, is_active=True)
    related_products = Product.objects.filter(
        is_active=True
    ).exclude(id=product_id)[:4]

    context = {
        'product': product,
        'related_products': related_products,
    }
    return render(request, 'user/product_detail.html', context)


# Cart Views
@login_required(login_url='/login')
def view_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    context = {
        'cart': cart,
    }
    return render(request, 'user/cart.html', context)


@login_required(login_url='/login')
def add_to_cart(request, product_id):
    if request.method == 'POST':
        product = get_object_or_404(Product, id=product_id, is_active=True)
        quantity = int(request.POST.get('quantity', 1))

        cart, created = Cart.objects.get_or_create(user=request.user)

        # Check stock
        if product.stock < quantity:
            messages.error(request, f'Only {product.stock} items available in stock')
            return redirect('product_detail', product_id=product_id)

        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )

        if not created:
            cart_item.quantity += quantity
            cart_item.save()

        messages.success(request, f'{product.name} added to cart')
        return redirect('view_cart')

    return redirect('product_list')


@login_required(login_url='/login')
def update_cart_item(request, item_id):
    if request.method == 'POST':
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        action = request.POST.get('action')

        if action == 'increase':
            if cart_item.product.stock > cart_item.quantity:
                cart_item.quantity += 1
                cart_item.save()
                messages.success(request, 'Quantity increased')
            else:
                messages.error(request, 'Not enough stock available')
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                messages.success(request, 'Quantity decreased')
            else:
                messages.error(request, 'Minimum quantity is 1')
        elif action == 'remove':
            cart_item.delete()
            messages.success(request, 'Item removed from cart')

        return redirect('view_cart')

    return redirect('view_cart')


@login_required(login_url='/login')
def clear_cart(request):
    cart = get_object_or_404(Cart, user=request.user)
    cart.items.all().delete()
    messages.success(request, 'Cart cleared successfully')
    return redirect('view_cart')


# Wishlist Views
@login_required(login_url='/login')
def clear_wishlist(request):
    """Clear entire wishlist"""
    Wishlist.objects.filter(user=request.user).delete()
    messages.success(request, 'Your wishlist has been cleared')
    return redirect('wishlist')


@login_required(login_url='/login')
def add_multiple_to_cart(request):
    """AJAX endpoint to add multiple wishlist items to cart"""
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        try:
            data = json.loads(request.body)
            product_ids = data.get('product_ids', [])

            cart, created = Cart.objects.get_or_create(user=request.user)
            added_count = 0

            for product_id in product_ids:
                try:
                    product = Product.objects.get(id=product_id, is_active=True)
                    if product.stock > 0:
                        cart_item, created = CartItem.objects.get_or_create(
                            cart=cart,
                            product=product,
                            defaults={'quantity': 1}
                        )
                        if not created:
                            cart_item.quantity += 1
                            cart_item.save()
                        added_count += 1

                        # Remove from wishlist after adding to cart
                        Wishlist.objects.filter(user=request.user, product=product).delete()
                except Product.DoesNotExist:
                    continue

            return JsonResponse({
                'success': True,
                'message': f'{added_count} item(s) added to cart successfully'
            })

        except Exception as e:
            return JsonResponse({
                'success': False,
                'message': str(e)
            })

    return JsonResponse({'success': False, 'message': 'Invalid request'})


@login_required(login_url='/login')
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(user=request.user).select_related('product')

    # Get suggested products (products not in wishlist, in same category)
    if wishlist_items.exists():
        wishlist_product_ids = wishlist_items.values_list('product_id', flat=True)
        suggested_products = Product.objects.filter(
            is_active=True
        ).exclude(
            id__in=wishlist_product_ids
        ).order_by('-is_featured', '-created_at')[:8]
    else:
        suggested_products = Product.objects.filter(
            is_active=True,
            is_featured=True
        )[:8]

    context = {
        'wishlist_items': wishlist_items,
        'suggested_products': suggested_products,
    }
    return render(request, 'products/wishlist.html', context)


@login_required(login_url='/login')
def wishlist(request):
    wishlist_items = Wishlist.objects.filter(user=request.user)
    context = {
        'wishlist_items': wishlist_items,
    }
    return render(request, 'user/wishlist.html', context)


@login_required(login_url='/login')
def add_to_wishlist(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    wishlist_item, created = Wishlist.objects.get_or_create(
        user=request.user,
        product=product
    )

    if created:
        messages.success(request, f'{product.name} added to wishlist')
    else:
        messages.info(request, f'{product.name} is already in your wishlist')

    return redirect('product_detail', product_id=product_id)


@login_required(login_url='/login')
def remove_from_wishlist(request, product_id):
    Wishlist.objects.filter(user=request.user, product_id=product_id).delete()
    messages.success(request, 'Item removed from wishlist')
    return redirect('wishlist')


# Order Views
@login_required(login_url='/login')
def checkout(request):
    cart = get_object_or_404(Cart, user=request.user)

    if cart.total_items == 0:
        messages.error(request, 'Your cart is empty')
        return redirect('view_cart')

    # Check stock for all items
    for item in cart.items.all():
        if item.product.stock < item.quantity:
            messages.error(request, f'{item.product.name} has only {item.product.stock} items in stock')
            return redirect('view_cart')

    try:
        user_profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        user_profile = None

    context = {
        'cart': cart,
        'user_profile': user_profile,
    }
    return render(request, 'user/checkout.html', context)


@login_required(login_url='/login')
def create_order(request):
    if request.method == 'POST':
        cart = get_object_or_404(Cart, user=request.user)

        if cart.total_items == 0:
            messages.error(request, 'Your cart is empty')
            return redirect('view_cart')

        # Get form data
        shipping_address = request.POST.get('shipping_address')
        billing_address = request.POST.get('billing_address', shipping_address)
        customer_name = request.POST.get('customer_name')
        customer_email = request.POST.get('customer_email')
        customer_phone = request.POST.get('customer_phone')
        payment_mode = request.POST.get('payment_mode')
        gst_number = request.POST.get('gst_number', '')
        notes = request.POST.get('notes', '')

        # Calculate amounts
        subtotal = cart.total_price
        shipping_charge = Decimal('0.00')  # You can implement shipping calculation
        tax_rate = Decimal('0.18')  # 18% GST
        tax_amount = subtotal * tax_rate
        final_amount = subtotal + shipping_charge + tax_amount

        # Create order
        order = Order.objects.create(
            user=request.user,
            total_amount=subtotal,
            discount_amount=Decimal('0.00'),
            tax_amount=tax_amount,
            shipping_charge=shipping_charge,
            final_amount=final_amount,
            shipping_address=shipping_address,
            billing_address=billing_address,
            customer_name=customer_name,
            customer_email=customer_email,
            customer_phone=customer_phone,
            payment_mode=payment_mode,
            gst_number=gst_number if gst_number else None,
            is_gst_invoice=bool(gst_number),
            notes=notes,
        )

        # Create order items
        for cart_item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=cart_item.product,
                quantity=cart_item.quantity,
                price=cart_item.product.price,
                discount_price=cart_item.product.discount_price,
                total_price=cart_item.total_price
            )

            # Update stock
            cart_item.product.stock -= cart_item.quantity
            cart_item.product.save()

        # Create initial tracking
        OrderTracking.objects.create(
            order=order,
            status='Order Placed',
            description='Your order has been placed successfully',
            location='Warehouse'
        )

        # Clear cart
        cart.items.all().delete()

        messages.success(request, f'Order created successfully! Order ID: {order.order_id}')

        if payment_mode == 'online':
            return redirect('payment_page', order_id=order.id)
        else:
            return redirect('order_confirmation', order_id=order.id)

    return redirect('checkout')


@login_required(login_url='/login')
def order_confirmation(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    context = {
        'order': order,
        # You can add more context if needed
    }
    return render(request, 'user/order_confirmation.html', context)


@login_required(login_url='/login')
def order_list(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    context = {
        'orders': orders,
    }
    return render(request, 'user/order_list.html', context)


@login_required(login_url='/login')
def order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    tracking = order.trackings.all()
    context = {
        'order': order,
        'tracking': tracking,
    }
    return render(request, 'user/order_detail.html', context)


@login_required(login_url='/login')
def order_tracking(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)
    tracking = order.trackings.all()
    context = {
        'order': order,
        'tracking': tracking,
    }
    return render(request, 'user/order_tracking.html', context)


@login_required(login_url='/login')
def download_invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # Create HTML invoice
    from django.template.loader import render_to_string
    from io import BytesIO
    from xhtml2pdf import pisa  # Import from the new library

    html_string = render_to_string('user/invoice_template.html', {'order': order})

    # Create PDF in memory
    pdf_buffer = BytesIO()
    pisa_status = pisa.CreatePDF(html_string, dest=pdf_buffer)

    if pisa_status.err:
        return HttpResponse('PDF generation error', status=500)

    # Create HTTP response
    pdf_buffer.seek(0)  # Move to the beginning of the buffer
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{order.order_id}.pdf"'

    return response

# Payment Views
@login_required(login_url='/login')
def payment_page(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    if order.payment_status == 'completed':
        messages.info(request, 'Payment already completed for this order')
        return redirect('order_detail', order_id=order_id)

    context = {
        'order': order,
    }
    return render(request, 'user/payment.html', context)


@login_required(login_url='/login')
def process_payment(request, order_id):
    if request.method == 'POST':
        order = get_object_or_404(Order, id=order_id, user=request.user)
        payment_method = request.POST.get('payment_method')

        # Simulate payment processing
        # In real implementation, integrate with payment gateway

        order.payment_status = 'completed'
        order.payment_id = f"PAY{str(uuid.uuid4().int)[:12]}"
        order.save()

        # Update tracking
        OrderTracking.objects.create(
            order=order,
            status='Payment Received',
            description=f'Payment received via {payment_method}',
            location='Payment Gateway'
        )

        messages.success(request, 'Payment completed successfully!')
        return redirect('order_confirmation', order_id=order_id)

    return redirect('payment_page', order_id=order_id)


# AJAX Views for cart updates
@login_required(login_url='/login')
def update_cart_ajax(request):
    if request.method == 'POST' and request.headers.get('x-requested-with') == 'XMLHttpRequest':
        data = json.loads(request.body)
        item_id = data.get('item_id')
        action = data.get('action')

        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)

        if action == 'increase':
            if cart_item.product.stock > cart_item.quantity:
                cart_item.quantity += 1
                cart_item.save()
                success = True
            else:
                success = False
                message = 'Not enough stock available'
        elif action == 'decrease':
            if cart_item.quantity > 1:
                cart_item.quantity -= 1
                cart_item.save()
                success = True
            else:
                success = False
                message = 'Minimum quantity is 1'
        elif action == 'remove':
            cart_item.delete()
            success = True

        if success:
            cart = Cart.objects.get(user=request.user)
            response_data = {
                'success': True,
                'item_total': str(cart_item.total_price) if action != 'remove' else '0.00',
                'cart_total': str(cart.total_price),
                'cart_items': cart.total_items,
            }
        else:
            response_data = {
                'success': False,
                'message': message
            }

        return JsonResponse(response_data)

    return JsonResponse({'success': False, 'message': 'Invalid request'})


# LaptopUser/views.py
from django.shortcuts import get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from .models import Order, OrderTracking


@login_required
def cancel_order(request, order_id):
    """
    Simple function to cancel order
    """
    # Get the order (only if it belongs to current user)
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # Check if order can be cancelled
    if order.order_status in ['pending', 'confirmed']:
        # Update order status
        order.order_status = 'cancelled'
        order.save()

        # Add tracking entry
        OrderTracking.objects.create(
            order=order,
            status='Cancelled',
            description='Order cancelled by customer'
        )

        # Show success message
        messages.success(request, f'Order #{order.order_id} has been cancelled.')
    else:
        # Show error message
        messages.error(request, f'Cannot cancel order. Current status: {order.get_order_status_display()}')

    # Redirect back to order detail page
    return redirect('order_detail', order_id=order_id)