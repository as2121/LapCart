from django.urls import path
from . import views
urlpatterns=[
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),




    # Product URLs
    path('products/', views.product_list, name='product_list'),
    path('', views.product_list, name='product_list'),
    path('products/<int:product_id>/', views.product_detail, name='product_detail'),

    # Cart URLs
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/update/<int:item_id>/', views.update_cart_item, name='update_cart_item'),
    path('cart/clear/', views.clear_cart, name='clear_cart'),
    path('cart/update-ajax/', views.update_cart_ajax, name='update_cart_ajax'),

    # Wishlist URLs
    path('wishlist/', views.wishlist, name='wishlist'),
    path('wishlist/add/<int:product_id>/', views.add_to_wishlist, name='add_to_wishlist'),
    path('wishlist/remove/<int:product_id>/', views.remove_from_wishlist, name='remove_from_wishlist'),
    path('wishlist/clear/', views.clear_wishlist, name='clear_wishlist'),
    path('wishlist/add-multiple/', views.add_multiple_to_cart, name='add_multiple_to_cart'),

    # Order URLs
    path('checkout/', views.checkout, name='checkout'),
    path('order/create/', views.create_order, name='create_order'),
    path('order/confirmation/<int:order_id>/', views.order_confirmation, name='order_confirmation'),
    path('orders/', views.order_list, name='order_list'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    path('orders/tracking/<int:order_id>/', views.order_tracking, name='order_tracking'),
    path('orders/invoice/<int:order_id>/', views.download_invoice, name='download_invoice'),
    path('cancel/<int:order_id>/', views.cancel_order, name='cancel_order'),

    # Payment URLs
    path('payment/<int:order_id>/', views.payment_page, name='payment_page'),
    path('payment/process/<int:order_id>/', views.process_payment, name='process_payment'),


]
