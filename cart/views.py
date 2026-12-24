from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from shop.models import Product
from .models import CartItem, Order, OrderItem
from django.contrib import messages

import razorpay
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

from django.contrib.auth.decorators import user_passes_test

def is_vendor(user):
    return user.is_authenticated and user.role == 'vendor'

def is_admin(user):
    return user.is_authenticated and (user.is_superuser or user.role == 'admin')

@user_passes_test(is_vendor)
def vendor_orders(request):
    # Get products created by the logged-in vendor
    vendor_products = Product.objects.filter(vendor=request.user)
    order_items = OrderItem.objects.filter(product__in=vendor_products).select_related('order', 'product')

    return render(request, 'cart/vendor_orders.html', {
        'order_items': order_items,
    })

@user_passes_test(is_admin)
def manage_orders(request):
    orders = Order.objects.all().order_by('-created_at')

    if request.method == "POST":
        order_id = request.POST.get('order_id')
        status = request.POST.get('status')
        order = Order.objects.get(id=order_id)
        order.status = status
        order.save()
        messages.success(request, f"Order #{order.id} status updated to {status.capitalize()}.")
        return redirect('manage_orders')

    return render(request, 'cart/manage_orders.html', {'orders': orders})


@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id, status='approved')
    cart_item, created = CartItem.objects.get_or_create(user=request.user, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    messages.success(request, f"{product.name} added to cart successfully!")

    # Check if buy_now parameter is present
    if request.GET.get('buy_now'):
        return redirect('cart:checkout')

    return redirect('product_list')

@login_required
def view_cart(request):
    cart_items = CartItem.objects.filter(user=request.user)
    total = sum(item.subtotal() for item in cart_items)
    return render(request, 'cart/view_cart.html', {'cart_items': cart_items, 'total': total})

@login_required
def remove_from_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, user=request.user)

    # Check if quantity parameter is provided for quantity update
    quantity = request.GET.get('quantity')
    if quantity:
        try:
            new_quantity = int(quantity)
            if new_quantity > 0:
                item.quantity = new_quantity
                item.save()
                messages.success(request, f"Quantity updated to {new_quantity}.")
                return redirect('cart:view_cart')
        except ValueError:
            pass

    item.delete()
    messages.success(request, "Item removed from cart.")
    return redirect('cart:view_cart')

@login_required
def checkout(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items:
        messages.warning(request, "Your cart is empty.")
        return redirect('product_list')

    total = sum(item.subtotal() for item in cart_items)

    if request.method == "POST":
        order = Order.objects.create(user=request.user, total_amount=total)
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price=item.product.price
            )
        cart_items.delete()
        messages.success(request, f"Order #{order.id} placed successfully!")
        return redirect('order_history')

    return render(request, 'cart/checkout.html', {'cart_items': cart_items, 'total': total})

@login_required
def initiate_payment(request):
    cart_items = CartItem.objects.filter(user=request.user)
    if not cart_items:
        messages.warning(request, "Your cart is empty.")
        return redirect('product_list')

    total = sum(item.subtotal() for item in cart_items)
    if not settings.RAZORPAY_KEY_ID or not settings.RAZORPAY_KEY_SECRET.strip():
        messages.error(request, "Online payments are not configured.")
        return redirect('cart:checkout')

    client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))
    payment = client.order.create({
        "amount": int(total * 100), 
        "currency": "INR",
        "payment_capture": "1",
        "notes": {
            "user_id": str(request.user.id),
            "user_email": request.user.email
        }
    })


    request.session['razorpay_order_id'] = payment['id']
    request.session['total'] = float(total)

    return render(request, 'cart/payment.html', {
        'cart_items': cart_items,
        'total': total,
        'razorpay_order_id': payment['id'],
        'razorpay_key': settings.RAZORPAY_KEY_ID,
    })

@csrf_exempt
def payment_success(request):
    order_id = request.session.get('razorpay_order_id')
    total = request.session.get('total')
    if not order_id:
        return JsonResponse({'error': 'No payment found'})

    cart_items = CartItem.objects.filter(user=request.user)
    order = Order.objects.create(user=request.user, total_amount=total, status='confirmed')
    for item in cart_items:
        OrderItem.objects.create(order=order, product=item.product, quantity=item.quantity, price=item.product.price)
    cart_items.delete()

    messages.success(request, f"Payment successful! Order #{order.id} confirmed.")
    return redirect('order_history')

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'cart/order_history.html', {'orders': orders})

@login_required
def admin_orders(request):
    if request.user.role != 'admin':
        return redirect('product_list')
    orders = Order.objects.all().order_by('-created_at')
    return render(request, 'cart/admin_orders.html', {'orders': orders})
