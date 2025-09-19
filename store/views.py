from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from .models import Product, Order, OrderItem, Category
from .forms import CheckoutForm
from django.conf import settings
import razorpay
from xhtml2pdf import pisa
from django.template.loader import get_template

client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

# Home page
def home(request):
    products = Product.objects.all()
    cart = request.session.get('cart', {})
    cart_count = sum(item['quantity'] for item in cart.values())
    return render(request, 'store/home.html', {'products': products, 'cart_count': cart_count})

from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Product

# Add to cart
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        cart[str(product_id)]['quantity'] += 1
    else:
        cart[str(product_id)] = {
            'name': product.name,
            'price': float(product.price),
            'quantity': 1,
            'image': product.image.url  # store image URL
        }

    request.session['cart'] = cart
    request.session.modified = True

    return JsonResponse({
        'status': 'success', 
        'cart_count': sum(item['quantity'] for item in cart.values())
    })

from django.http import JsonResponse

def remove_from_cart(request, product_id):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        del cart[str(product_id)]

    request.session['cart'] = cart
    request.session.modified = True

    total = sum(item['price'] * item['quantity'] for item in cart.values())
    cart_count = sum(item['quantity'] for item in cart.values())

    return JsonResponse({
        'status': 'success',
        'cart_count': cart_count,
        'total': total
    })





# View cart
def view_cart(request):
    cart = request.session.get('cart', {})
    total = 0
    for pid, item in cart.items():
        item['total_price'] = item['price'] * item['quantity']  # add total per item
        total += item['total_price']
    cart_count = sum(item['quantity'] for item in cart.values())

    return render(request, 'store/cart.html', {
        'cart': cart,
        'total': total,
        'cart_count': cart_count
    })

def payment_option(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'store/payment_option.html', {'order': order})

def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        return redirect('home')

    total = sum(item['price'] * item['quantity'] for item in cart.values())

    if request.method == 'POST':
        form = CheckoutForm(request.POST)
        if form.is_valid():
            # Save order
            order = form.save(commit=False)
            order.total = total
            order.paid = False  # payment not done yet
            order.save()

            # Save order items
            for pid, item in cart.items():
                product = Product.objects.get(id=pid)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=item['quantity'],
                    price=item['price']
                )

            # Clear cart
            request.session['cart'] = {}

            # Redirect to payment options page
            return redirect('payment_option', order_id=order.id)

    else:
        form = CheckoutForm()

    return render(request, 'store/checkout.html', {'form': form, 'total': total})

def simulate_payment(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.paid = True  # simulate success
    order.save()
    return redirect('generate_invoice', order_id=order.id)

# views.py
def update_quantity(request, product_id, action):
    cart = request.session.get('cart', {})

    if str(product_id) in cart:
        if action == 'inc':
            cart[str(product_id)]['quantity'] += 1
        elif action == 'dec':
            cart[str(product_id)]['quantity'] -= 1
            if cart[str(product_id)]['quantity'] <= 0:
                del cart[str(product_id)]

    request.session['cart'] = cart
    request.session.modified = True

    total = sum(item['price'] * item['quantity'] for item in cart.values())
    cart_count = sum(item['quantity'] for item in cart.values())
    item_total = cart[str(product_id)]['price'] * cart[str(product_id)]['quantity'] if str(product_id) in cart else 0
    qty = cart[str(product_id)]['quantity'] if str(product_id) in cart else 0

    return JsonResponse({
        'status': 'success',
        'cart_count': cart_count,
        'total': total,
        'item_total': item_total,
        'quantity': qty
    })


# Invoice PDF
def generate_invoice(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    template = get_template('store/invoice.html')
    html = template.render({'order': order})
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="Invoice_{order.id}.pdf"'
    pisa.CreatePDF(html, dest=response)
    return response
