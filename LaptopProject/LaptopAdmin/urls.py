# core/urls.py (update)
from django.urls import path
from . import views

urlpatterns = [
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('logout/', views.logout_view),
    path('login/', views.login_view),


    path('search/', views.product_search, name='product_search'),
    path('create/', views.product_create, name='product_create'),
    path('featured/', views.featured_products, name='featured_products'),
    path('condition/<str:condition>/', views.products_by_condition, name='products_by_condition'),
    path('det/<i>/', views.product_detail, name='product_detail'),
    path('edit/<i>/', views.product_update, name='product_update'),
    path('delete/<i>', views.product_delete, name='product_delete'),

    path('orders/', views.order_list, name='admin_order_list'),
    path('orders/<int:order_id>/', views.order_detail, name='admin_order_detail'),
    path('orders/<int:order_id>/update-status/', views.update_order_status, name='admin_update_order_status'),
    path('orders/<int:order_id>/update-payment/', views.update_payment_status, name='admin_update_payment_status'),
    path('orders/<int:order_id>/add-note/', views.add_order_note, name='admin_add_order_note'),
    path('orders/<int:order_id>/update-admin/', views.update_admin_order, name='admin_update_admin_order'),
    path('orders/<int:order_id>/assign-delivery/', views.assign_delivery, name='admin_assign_delivery'),
    path('orders/<int:order_id>/mark-delivered/', views.mark_as_delivered, name='admin_mark_delivered'),
    path('orders/<int:order_id>/cancel/', views.cancel_order_admin, name='admin_cancel_order'),

    # Customers
    path('customers/', views.customer_list, name='admin_customer_list'),
    path('customers/<int:user_id>/', views.customer_detail, name='admin_customer_detail'),

    # Delivery Management
    path('delivery-agents/', views.manage_delivery_agents, name='admin_manage_delivery_agents'),
    path('delivery-agents/<int:agent_id>/toggle/', views.toggle_agent_status, name='admin_toggle_agent_status'),

    # Reports
    path('reports/', views.reports, name='admin_reports'),


    # AJAX endpoints
    path('ajax/get-product-details/', views.get_product_details, name='admin_get_product_details'),
    path('ajax/orders/<int:order_id>/update/', views.update_order_ajax, name='admin_update_order_ajax'),

]