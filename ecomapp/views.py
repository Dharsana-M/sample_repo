from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.contrib import messages
from django.conf import settings
from django.db.models import Count

from .models import Product
from .forms import ProductForm

import stripe


# Home page
def home(request):
    products = Product.objects.all().order_by('-created_at')
    return render(request, 'ecomapp/home.html', {'products': products})


# Dashboard redirect
@login_required
def dashboard(request):

    if request.user.is_superuser:
        return redirect('admin_dashboard')

    if request.user.profile.role == 'vendor':
        return redirect('vendor_dashboard')

    return redirect('customer_dashboard')


# Admin dashboard
@login_required
@user_passes_test(lambda user: user.is_superuser)
def admin_dashboard(request):

    products = Product.objects.all()
    users = User.objects.all()

    context = {
        'products': products,
        'users': users,
    }

    return render(request, 'ecomapp/admin_dashboard.html', context)


# Vendor dashboard
@login_required
def vendor_dashboard(request):

    if request.user.profile.role != 'vendor':
        return redirect('dashboard')

    products = Product.objects.filter(vendor=request.user)

    return render(
        request,
        'ecomapp/vendor_dashboard.html',
        {'products': products}
    )


# Customer dashboard
@login_required
def customer_dashboard(request):

    if request.user.profile.role != 'customer':
        return redirect('dashboard')

    products = Product.objects.all()

    return render(
        request,
        'ecomapp/customer_dashboard.html',
        {'products': products}
    )


# Add product
@login_required
def add_product(request):

    if request.user.profile.role != 'vendor':
        return redirect('dashboard')

    if request.method == 'POST':
        form = ProductForm(request.POST)

        if form.is_valid():
            product = form.save(commit=False)
            product.vendor = request.user
            product.save()

            messages.success(request, 'Product added successfully!')
            return redirect('vendor_dashboard')

    else:
        form = ProductForm()

    return render(request, 'ecomapp/product_form.html', {'form': form})


# Payment success
def payment_success(request):
    return render(request, 'ecomapp/payment_success.html')


# Payment cancel
def payment_cancel(request):
    return render(request, 'ecomapp/payment_cancel.html')



@login_required
def buy_product(request, product_id):

    if request.user.profile.role != 'customer':
        return redirect('dashboard')

    product = get_object_or_404(
        Product,
        id=product_id
    )

    if product.price <= 0:
        messages.error(request, 'Invalid product price.')
        return redirect('home')

    stripe.api_key = settings.STRIPE_SECRET_KEY

    try:
        checkout_session = stripe.checkout.Session.create(

            mode='payment',

            line_items=[
                {
                    'price_data': {
                        'currency': 'inr',
                        'product_data': {
                            'name': product.name,
                        },
                        'unit_amount': int(product.price * 100),
                    },
                    'quantity': 1,
                }
            ],

            success_url=request.build_absolute_uri(
                '/payment-success/'
            ),

            cancel_url=request.build_absolute_uri(
                '/payment-cancel/'
            ),

            metadata={
                'product_id': str(product.id),
                'user_id': str(request.user.id),
            }
        )

        return redirect(checkout_session.url)

    except stripe.StripeError as e:
        messages.error(request, 'Unable to start payment. Please try again.')
        print('STRIPE ERROR:', e)
        return redirect('home')
