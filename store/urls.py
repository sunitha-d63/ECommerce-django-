from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('cart/', views.view_cart, name='view_cart'),
    path('cart/add/<int:product_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:product_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/<int:product_id>/<str:action>/', views.update_quantity, name='update_quantity'),
    path('checkout/', views.checkout, name='checkout'),
    path('payment-option/<int:order_id>/', views.payment_option, name='payment_option'),
    path('simulate-payment/<int:order_id>/', views.simulate_payment, name='simulate_payment'),
    path('invoice/<int:order_id>/', views.generate_invoice, name='generate_invoice'),
]

