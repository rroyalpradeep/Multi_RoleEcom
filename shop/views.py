from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Product
from .forms import ProductForm
from django.core.paginator import Paginator, EmptyPage, PageNotAnInteger
from django.db.models import Q
from .models import Product

from shop.utils import generate_recommendations_for_user
from shop.models import ProductRecommendation

def shop_home(request):
    cards = [
        {"icon": "✨", "title": "Featured Products", "description": "Highlight your best-selling items and promote special offers.",
         "link": "{% url 'product_list' %}", "button_text": "View Products", "text_color": "text-indigo-600 dark:text-indigo-300", "bg_color": "bg-indigo-600 hover:bg-indigo-500"},
        {"icon": "📦", "title": "Manage Inventory", "description": "Add, update, or remove products directly from your dashboard.",
         "link": "{% url 'vendor_products' %}", "button_text": "Go to Inventory", "text_color": "text-green-600 dark:text-green-300", "bg_color": "bg-green-600 hover:bg-green-500"},
        {"icon": "📊", "title": "View Analytics", "description": "Track performance, sales growth, and user engagement metrics.",
         "link": "{% url 'analytics' %}", "button_text": "Open Analytics", "text_color": "text-pink-600 dark:text-pink-300", "bg_color": "bg-pink-600 hover:bg-pink-500"},
        {"icon": "🧰", "title": "Vendor Tools", "description": "Access order management, pricing, and revenue insights.",
         "link": "{% url 'vendor_dashboard' %}", "button_text": "Vendor Dashboard", "text_color": "text-yellow-600 dark:text-yellow-300", "bg_color": "bg-yellow-500 hover:bg-yellow-400"},
        {"icon": "👤", "title": "User Dashboard", "description": "Manage your orders, wishlist, and account settings easily.",
         "link": "{% url 'user_dashboard' %}", "button_text": "User Dashboard", "text_color": "text-blue-600 dark:text-blue-300", "bg_color": "bg-blue-600 hover:bg-blue-500"},
        {"icon": "💬", "title": "Support", "description": "Need help? Reach out to our support team anytime.",
         "link": "#", "button_text": "Contact Support", "text_color": "text-purple-600 dark:text-purple-300", "bg_color": "bg-purple-600 hover:bg-purple-500"},
    ]
    return render(request, "shop_home.html", {"cards": cards})

    
@login_required
def user_dashboard(request):
    generate_recommendations_for_user(request.user)
    recommendations = ProductRecommendation.objects.filter(user=request.user)
    return render(request, 'accounts/user_dashboard.html', {'recommendations': recommendations})


def product_detail(request, pk):
    product = get_object_or_404(Product, pk=pk, is_approved=True)
    return render(request, 'shop/product_detail.html', {'product': product})

@login_required
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.vendor = request.user
            product.save()
            return redirect('vendor_dashboard')
    else:
        form = ProductForm()
    return render(request, 'shop/product_form.html', {'form': form})

@login_required
def create_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save(commit=False)
            product.vendor = request.user
            product.save()
            return redirect('vendor_products')
    else:
        form = ProductForm()
    return render(request, 'shop/create_product.html', {'form': form})

@login_required
def admin_approvals(request):
    if not request.user.is_superuser:
        return redirect('shop:home')

    products = Product.objects.filter(is_approved=False)
    return render(request, 'shop/admin_approvals.html', {'products': products})

@login_required
def approve_product(request, pk):
    if not request.user.is_superuser:
        return redirect('shop:home')
    
    product = get_object_or_404(Product, pk=pk)
    product.is_approved = True  
    product.save()
    return redirect('admin_approvals')

@login_required
def reject_product(request, pk):
    if not request.user.is_superuser:
        return redirect('shop:home')
    
    product = get_object_or_404(Product, pk=pk)
    product.delete()
    return redirect('admin_approvals')

def product_list(request):
    """
    Public product listing (users): supports search, vendor filter, price range, status, pagination.
    """
    qs = Product.objects.filter(is_approved=True)  

    # GET params
    q = request.GET.get('q', '').strip()
    vendor = request.GET.get('vendor', '').strip()
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    page = request.GET.get('page', 1)
    sort = request.GET.get('sort', '') 

    # search by name or description
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))

    # vendor filter (username)
    if vendor:
        qs = qs.filter(vendor__username__icontains=vendor)

    # price filters
    if min_price:
        try:
            qs = qs.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            qs = qs.filter(price__lte=float(max_price))
        except ValueError:
            pass

    # sorting
    if sort == 'price_asc':
        qs = qs.order_by('price')
    elif sort == 'price_desc':
        qs = qs.order_by('-price')
    else:
        qs = qs.order_by('-created_at')

    # Pagination
    paginator = Paginator(qs, 9)  # 9 items per page
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    # keep other params for pagination links
    params = request.GET.copy()
    if 'page' in params:
        del params['page']
    querystring = params.urlencode()

    context = {
        'products': products,
        'querystring': querystring,
        'q': q,
        'vendor_filter': vendor,
        'min_price': min_price,
        'max_price': max_price,
        'sort': sort,
    }
    return render(request, 'shop/product_list_search.html', context)


from django.contrib.auth.decorators import login_required

@login_required
def vendor_products(request):
    qs = Product.objects.filter(vendor=request.user).order_by('-created_at')

    q = request.GET.get('q', '').strip()
    status = request.GET.get('status', '').strip() 
    min_price = request.GET.get('min_price', '').strip()
    max_price = request.GET.get('max_price', '').strip()
    page = request.GET.get('page', 1)

    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(description__icontains=q))

    if status:
        if status == 'pending':
            qs = qs.filter(is_approved=False)
        elif status == 'approved':
            qs = qs.filter(is_approved=True)

    if min_price:
        try:
            qs = qs.filter(price__gte=float(min_price))
        except ValueError:
            pass
    if max_price:
        try:
            qs = qs.filter(price__lte=float(max_price))
        except ValueError:
            pass

    paginator = Paginator(qs, 9)
    try:
        products = paginator.page(page)
    except PageNotAnInteger:
        products = paginator.page(1)
    except EmptyPage:
        products = paginator.page(paginator.num_pages)

    params = request.GET.copy()
    if 'page' in params:
        del params['page']
    querystring = params.urlencode()

    context = {
        'products': products,
        'querystring': querystring,
        'q': q,
        'status': status,
        'min_price': min_price,
        'max_price': max_price,
    }
    return render(request, 'shop/vendor_products_search.html', context)


@login_required
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk, vendor=request.user)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            messages.success(request, 'Product updated successfully!')
            return redirect('vendor_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'shop/product_form.html', {'form': form, 'product': product})


@login_required
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk, vendor=request.user)
    if request.method == 'POST':
        product.delete()
        messages.success(request, 'Product deleted successfully!')
        return redirect('vendor_products')
    return render(request, 'shop/delete_product.html', {'product': product})
