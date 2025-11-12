from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.utils import timezone
from datetime import timedelta
from django.conf import settings

from .forms import UserSignupForm, VendorSignupForm, ProfileForm
from .models import CustomUser, EmailOTP, Profile
from .utils import send_otp_email

from shop.models import Product, ActivityLog, ProductRecommendation
from shop.utils import generate_recommendations_for_user

from django.db.models import Sum, F, FloatField
from django.contrib.auth.decorators import login_required
from shop.models import Order
from cart.models import OrderItem

from django.db.models import Sum

@login_required
def analytics_dashboard(request):
    monthly_sales = (
        Order.objects.values('month')
        .annotate(total_sales=Sum('amount'))
        .order_by('month')
    )

    total_sales_sum = sum(item['total_sales'] for item in monthly_sales) if monthly_sales else 0

    context = {
        'monthly_sales': monthly_sales,
        'total_sales_sum': total_sales_sum,
    }
    return render(request, 'accounts/analytics_dashboard.html', context)


@login_required
def vendor_analytics(request):
    if not hasattr(request.user, 'role') or request.user.role != 'vendor':
        return redirect('home')

    # Get vendor's products
    vendor_products = Product.objects.filter(vendor=request.user, is_approved=True)

    # Calculate total earnings from completed orders
    total_earnings = 0
    monthly_earnings = []

    # Get orders containing vendor's products
    for product in vendor_products:
        order_items = OrderItem.objects.filter(
            product=product,
            order__status__in=['confirmed', 'shipped', 'delivered']
        )

        for item in order_items:
            total_earnings += item.price * item.quantity

            # Group by month for chart
            month_key = item.order.created_at.strftime('%Y-%m')
            month_found = False
            for month_data in monthly_earnings:
                if month_data['month'] == month_key:
                    month_data['earnings'] += item.price * item.quantity
                    month_found = True
                    break
            if not month_found:
                monthly_earnings.append({
                    'month': month_key,
                    'earnings': item.price * item.quantity
                })

    # Sort monthly earnings by month
    monthly_earnings.sort(key=lambda x: x['month'])

    # Product performance
    product_performance = []
    for product in vendor_products:
        sold_quantity = OrderItem.objects.filter(
            product=product,
            order__status__in=['confirmed', 'shipped', 'delivered']
        ).aggregate(total_sold=Sum('quantity'))['total_sold'] or 0

        earnings = OrderItem.objects.filter(
            product=product,
            order__status__in=['confirmed', 'shipped', 'delivered']
        ).aggregate(total_earnings=Sum('price'))['total_earnings'] or 0

        product_performance.append({
            'product': product,
            'sold_quantity': sold_quantity,
            'earnings': earnings
        })

    # Sort by earnings descending
    product_performance.sort(key=lambda x: x['earnings'], reverse=True)

    context = {
        'total_earnings': total_earnings,
        'monthly_earnings': monthly_earnings,
        'product_performance': product_performance,
        'total_products': vendor_products.count(),
    }
    return render(request, 'accounts/vendor_analytics.html', context)

# -------------------------------------------
# USER SIGNUP
# -------------------------------------------
def user_signup(request):
    """Signup for regular user - sends OTP for verification"""
    form = UserSignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.is_active = False
        user.save()

        otp = send_otp_email(user, 'signup')
        EmailOTP.objects.create(user=user, otp=otp, purpose='signup')

        messages.success(request, "OTP sent to your email. Please verify to continue.")
        return redirect('verify_otp', user_id=user.id, purpose='signup')

    return render(request, 'accounts/signup.html', {'form': form, 'title': 'User Signup'})


# -------------------------------------------
# VENDOR SIGNUP
# -------------------------------------------
def vendor_signup(request):
    """Signup for vendor - sends OTP for verification"""
    form = VendorSignupForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save(commit=False)
        user.is_active = False
        user.save()

        otp = send_otp_email(user, 'signup')
        EmailOTP.objects.create(user=user, otp=otp, purpose='signup')

        messages.success(request, "OTP sent to your email. Please verify to continue.")
        return redirect('verify_otp', user_id=user.id, purpose='signup')

    return render(request, 'accounts/signup.html', {'form': form, 'title': 'Vendor Signup'})


# -------------------------------------------
# LOGIN VIEW (OTP-based)
# -------------------------------------------
def login_view(request):
    """Login with OTP verification"""
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")
        remember = request.POST.get("remember")

        try:
            user = CustomUser.objects.get(email=email)
            if user.check_password(password) and user.is_active:
                otp = send_otp_email(user, 'login')
                EmailOTP.objects.create(user=user, otp=otp, purpose='login')
                return redirect('verify_otp', user_id=user.id, purpose='login')
            else:
                messages.error(request, "Invalid email or password.")
        except CustomUser.DoesNotExist:
            messages.error(request, "Invalid email or password.")

    return render(request, "accounts/login.html")


# -------------------------------------------
# OTP VERIFICATION
# -------------------------------------------
def verify_otp(request, user_id, purpose):
    """Verify OTP for signup/login"""
    user = get_object_or_404(CustomUser, id=user_id)
    otp_record = EmailOTP.objects.filter(user=user, purpose=purpose).last()

    if request.method == 'POST':
        entered_otp = request.POST.get('otp')

        if otp_record and otp_record.otp == entered_otp:
            if timezone.now() - otp_record.created_at < timedelta(minutes=5):
                otp_record.is_verified = True
                otp_record.save()

                user.is_active = True
                user.save()
                login(request, user)
                messages.success(request, "OTP verified successfully!")

                # Role-based redirect
                if user.is_superuser:
                    return redirect('admin_dashboard')
                elif hasattr(user, 'role') and user.role == 'vendor' and user.is_verified:
                    return redirect('vendor_dashboard')
                elif hasattr(user, 'role') and user.role == 'vendor' and not user.is_verified:
                    messages.warning(request, "Your vendor account is pending admin approval.")
                    return redirect('home')
                else:
                    return redirect('user_dashboard')
            else:
                messages.error(request, "OTP expired. Please resend.")
        else:
            messages.error(request, "Invalid OTP.")

    return render(request, 'accounts/verify_otp.html', {'user': user, 'purpose': purpose})


# -------------------------------------------
# RESEND OTP
# -------------------------------------------
def resend_otp(request, user_id, purpose):
    """Resend new OTP"""
    user = get_object_or_404(CustomUser, id=user_id)
    otp = send_otp_email(user, purpose)
    EmailOTP.objects.create(user=user, otp=otp, purpose=purpose)
    messages.success(request, "A new OTP has been sent to your email.")
    return redirect('verify_otp', user_id=user.id, purpose=purpose)


# -------------------------------------------
# PROFILE MANAGEMENT
# -------------------------------------------
@login_required
def profile_view(request):
    """Profile management for user/vendor"""
    profile, _ = Profile.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Profile updated successfully.")
            return redirect('profile')
    else:
        form = ProfileForm(instance=profile)
    return render(request, 'accounts/profile.html', {'form': form})

# -------------------------------------------
# DASHBOARDS
# -------------------------------------------

@login_required
def user_dashboard(request):
    generate_recommendations_for_user(request.user)
    recommendations = ProductRecommendation.objects.filter(user=request.user)
    return render(request, 'accounts/user_dashboard.html', {
        'recommendations': recommendations,
    })


@login_required
def vendor_dashboard(request):
    products = Product.objects.filter(vendor=request.user).order_by('-created_at')
    logs = ActivityLog.objects.filter(user=request.user).order_by('-timestamp')[:10]
    return render(request, 'accounts/vendor_dashboard.html', {'products': products, 'logs': logs})


@login_required
def admin_dashboard(request):
    if not request.user.is_superuser and (not hasattr(request.user, 'role') or request.user.role != 'admin'):
        return redirect('home')
    return render(request, 'accounts/admin_dashboard.html')


@login_required
def manage_users(request):
    if not request.user.is_superuser and request.user.role != 'admin':
        return redirect('home')

    # Exclude superusers/admins from the user list to avoid accidental deletion
    users = CustomUser.objects.exclude(is_superuser=True).exclude(role='admin').order_by('-date_joined')
    products = Product.objects.all().order_by('-created_at')
    pending_vendors = CustomUser.objects.filter(role='vendor', is_verified=False)

    if request.method == 'POST':
        action = request.POST.get('action')
        user_id = request.POST.get('user_id')
        product_id = request.POST.get('product_id')

        if action == 'delete_user' and user_id:
            try:
                user = CustomUser.objects.get(id=user_id)
                # Prevent deletion of superusers or admins
                if user.is_superuser or user.role == 'admin':
                    messages.error(request, "Cannot delete admin users.")
                else:
                    user.delete()
                    messages.success(request, f"User {user.username} deleted successfully.")
            except CustomUser.DoesNotExist:
                messages.error(request, "User not found.")

        elif action == 'approve_vendor' and user_id:
            try:
                vendor = CustomUser.objects.get(id=user_id, role='vendor')
                vendor.is_verified = True
                vendor.save()
                messages.success(request, f"Vendor {vendor.username} approved successfully.")
            except CustomUser.DoesNotExist:
                messages.error(request, "Vendor not found.")

        elif action == 'reject_vendor' and user_id:
            try:
                vendor = CustomUser.objects.get(id=user_id, role='vendor')
                vendor.delete()  # Delete unverified vendor
                messages.success(request, f"Vendor {vendor.username} rejected and removed.")
            except CustomUser.DoesNotExist:
                messages.error(request, "Vendor not found.")

        elif action == 'approve_product' and product_id:
            try:
                product = Product.objects.get(id=product_id)
                product.status = 'approved'
                product.is_approved = True
                product.save()
                messages.success(request, f"Product '{product.name}' approved successfully.")
            except Product.DoesNotExist:
                messages.error(request, "Product not found.")

        elif action == 'reject_product' and product_id:
            try:
                product = Product.objects.get(id=product_id)
                product.status = 'rejected'
                product.is_approved = False
                product.save()
                messages.success(request, f"Product '{product.name}' rejected.")
            except Product.DoesNotExist:
                messages.error(request, "Product not found.")

        elif action == 'delete_product' and product_id:
            try:
                product = Product.objects.get(id=product_id)
                product.delete()
                messages.success(request, f"Product '{product.name}' deleted successfully.")
            except Product.DoesNotExist:
                messages.error(request, "Product not found.")

        return redirect('manage_users')

    context = {
        'users': users,
        'products': products,
        'pending_vendors': pending_vendors,
    }
    return render(request, 'accounts/manage_users.html', context)


# -------------------------------------------
# LOGOUT
# -------------------------------------------
def logout_view(request):
    logout(request)
    messages.info(request, "You have been logged out successfully.")
    return redirect("login")


# -------------------------------------------
# HOME PAGE
# -------------------------------------------
def home(request):
    return render(request, 'home.html')
