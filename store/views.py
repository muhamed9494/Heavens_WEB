"""
Views for Heaven Candles store with HTMX support.
"""
import json
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth import login
from django.contrib import messages
from django.http import JsonResponse, HttpResponse
from django.views.decorators.http import require_http_methods, require_POST
from django.db.models import Q
from django.core.paginator import Paginator

from .models import Product, Category, Cart, CartItem
from .forms import ProductForm, CategoryForm, RegisterForm, CartAddForm, CartUpdateForm


# =============================================================================
# Store Frontend Views
# =============================================================================

def home(request):
    """Home/Shop page with product grid and HTMX filtering."""
    products = Product.objects.filter(is_active=True).select_related('scent', 'color')
    scents = Category.objects.filter(type='scent', is_active=True)
    colors = Category.objects.filter(type='color', is_active=True)
    
    # HTMX filtering
    scent_id = request.GET.get('scent')
    color_id = request.GET.get('color')
    
    if scent_id:
        products = products.filter(scent_id=scent_id)
    if color_id:
        products = products.filter(color_id=color_id)
    
    # Pagination
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'scents': scents,
        'colors': colors,
        'selected_scent': int(scent_id) if scent_id else None,
        'selected_color': int(color_id) if color_id else None,
    }
    
    # Return partial for HTMX requests
    if request.headers.get('HX-Request'):
        return render(request, 'store/partials/product_grid.html', context)
    
    return render(request, 'store/home.html', context)


def product_detail(request, slug):
    """Product detail page."""
    product = get_object_or_404(Product, slug=slug, is_active=True)
    form = CartAddForm(initial={'product_id': product.id})
    
    context = {
        'product': product,
        'form': form,
    }
    return render(request, 'store/product_detail.html', context)


@require_POST
def add_to_cart(request):
    """HTMX endpoint to add product to cart."""
    form = CartAddForm(request.POST)
    
    if form.is_valid():
        product_id = form.cleaned_data['product_id']
        quantity = form.cleaned_data['quantity']
        
        product = get_object_or_404(Product, id=product_id, is_active=True)
        
        # Get or create cart
        if request.user.is_authenticated:
            cart, _ = Cart.objects.get_or_create(user=request.user)
        else:
            session_key = request.session.session_key
            if not session_key:
                request.session.create()
                session_key = request.session.session_key
            cart, _ = Cart.objects.get_or_create(session_key=session_key)
        
        # Add or update cart item
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': quantity}
        )
        
        if not created:
            cart_item.quantity += quantity
            cart_item.save()
        
        # Return updated cart count for navbar and trigger cart modal refresh
        if request.headers.get('HX-Request'):
            response = render(request, 'store/partials/cart_count.html', {'cart_count': cart.total_items})
            response['HX-Trigger'] = json.dumps({
                'cartUpdated': {'cart_count': cart.total_items},
                'notifyAdded': {'name': product.name}
            })
            return response
        
        return JsonResponse({'success': True, 'cart_count': cart.total_items})
    
    return JsonResponse({'success': False, 'errors': form.errors}, status=400)


def cart_view(request):
    """Cart page/slide-out modal."""
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, _ = Cart.objects.get_or_create(session_key=session_key)
    
    context = {'cart': cart}
    
    if request.headers.get('HX-Request'):
        return render(request, 'store/partials/cart_items.html', context)
    
    return render(request, 'store/cart.html', context)


@require_POST
def update_cart_item(request):
    """HTMX endpoint to update cart item quantity."""
    form = CartUpdateForm(request.POST)
    
    if form.is_valid():
        item_id = form.cleaned_data['item_id']
        quantity = form.cleaned_data['quantity']
        
        # Get cart item
        if request.user.is_authenticated:
            cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
        else:
            session_key = request.session.session_key
            cart_item = get_object_or_404(CartItem, id=item_id, cart__session_key=session_key)
        
        if quantity > 0:
            cart_item.quantity = quantity
            cart_item.save()
        else:
            cart_item.delete()
        
        # Return updated cart
        cart = cart_item.cart
        context = {'cart': cart}
        
        if request.headers.get('HX-Request'):
            response = render(request, 'store/partials/cart_items.html', context)
            response['HX-Trigger'] = 'cartUpdated'
            return response
        
        return JsonResponse({'success': True, 'cart_count': cart.total_items})
    
    return JsonResponse({'success': False, 'errors': form.errors}, status=400)


@require_POST
def remove_from_cart(request):
    """HTMX endpoint to remove item from cart."""
    item_id = request.POST.get('item_id')
    
    if request.user.is_authenticated:
        cart_item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    else:
        session_key = request.session.session_key
        cart_item = get_object_or_404(CartItem, id=item_id, cart__session_key=session_key)
    
    cart = cart_item.cart
    cart_item.delete()
    
    context = {'cart': cart}
    
    if request.headers.get('HX-Request'):
        response = render(request, 'store/partials/cart_items.html', context)
        response['HX-Trigger'] = 'cartUpdated'
        return response
    
    return JsonResponse({'success': True, 'cart_count': cart.total_items})


def shop(request):
    """Dedicated shopping page with search and filters."""
    products = Product.objects.filter(is_active=True).select_related('scent', 'color')
    scents = Category.objects.filter(type='scent', is_active=True)
    colors = Category.objects.filter(type='color', is_active=True)
    
    search_query = request.GET.get('search')
    scent_id = request.GET.get('scent')
    color_id = request.GET.get('color')
    
    if search_query:
        products = products.filter(
            Q(name__icontains=search_query) | Q(description__icontains=search_query)
        )
    if scent_id:
        products = products.filter(scent_id=scent_id)
    if color_id:
        products = products.filter(color_id=color_id)
    
    paginator = Paginator(products, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'scents': scents,
        'colors': colors,
        'selected_scent': int(scent_id) if scent_id else None,
        'selected_color': int(color_id) if color_id else None,
        'search_query': search_query or '',
    }
    
    if request.headers.get('HX-Request'):
        return render(request, 'store/partials/product_grid.html', context)
    
    return render(request, 'store/shop.html', context)


@require_POST
def clear_cart(request):
    """Clear all items from cart."""
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, _ = Cart.objects.get_or_create(session_key=session_key)
    
    cart.items.all().delete()
    
    if request.headers.get('HX-Request'):
        response = render(request, 'store/partials/cart_items.html', {'cart': cart})
        response['HX-Trigger'] = 'cartUpdated'
        return response
    
    return redirect('cart')


def register(request):
    """User registration."""
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Welcome to Heaven Candles!')
            return redirect('home')
    else:
        form = RegisterForm()
    
    return render(request, 'store/register.html', {'form': form})


# =============================================================================
# Custom Admin Dashboard Views
# =============================================================================

@staff_member_required
def dashboard(request):
    """Main dashboard view."""
    products = Product.objects.all().select_related('scent', 'color').order_by('-created_at')
    total_products = products.count()
    total_stock = sum(p.stock for p in products)
    low_stock = products.filter(stock__lt=5, stock__gt=0).count()
    out_of_stock = products.filter(stock=0).count()
    
    context = {
        'products': products[:10],
        'total_products': total_products,
        'total_stock': total_stock,
        'low_stock': low_stock,
        'out_of_stock': out_of_stock,
    }
    return render(request, 'dashboard/index.html', context)


@staff_member_required
def dashboard_products(request):
    """Product list for dashboard with HTMX support."""
    products = Product.objects.all().select_related('scent', 'color').order_by('-created_at')
    
    # Search
    search = request.GET.get('search')
    if search:
        products = products.filter(
            Q(name__icontains=search) | Q(description__icontains=search)
        )
    
    # Filter by status
    status = request.GET.get('status')
    if status == 'active':
        products = products.filter(is_active=True)
    elif status == 'inactive':
        products = products.filter(is_active=False)
    elif status == 'low_stock':
        products = products.filter(stock__lt=5, stock__gt=0)
    elif status == 'out_of_stock':
        products = products.filter(stock=0)
    
    context = {'products': products}
    
    if request.headers.get('HX-Request'):
        return render(request, 'dashboard/partials/product_list.html', context)
    
    return render(request, 'dashboard/products.html', context)


@staff_member_required
def dashboard_product_create(request):
    """Create new product (HTMX modal form)."""
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" created successfully.')
            
            if request.headers.get('HX-Request'):
                response = HttpResponse(status=204)
                response['HX-Trigger'] = 'productCreated'
                return response
            return redirect('dashboard_products')
    else:
        form = ProductForm()
    
    context = {'form': form, 'title': 'Add New Candle'}
    
    if request.headers.get('HX-Request'):
        return render(request, 'dashboard/partials/product_form.html', context)
    
    return render(request, 'dashboard/product_form.html', context)


@staff_member_required
def dashboard_product_edit(request, pk):
    """Edit product (HTMX modal form)."""
    product = get_object_or_404(Product, pk=pk)
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            product = form.save()
            messages.success(request, f'Product "{product.name}" updated successfully.')
            
            if request.headers.get('HX-Request'):
                response = HttpResponse(status=204)
                response['HX-Trigger'] = 'productUpdated'
                return response
            return redirect('dashboard_products')
    else:
        form = ProductForm(instance=product)
    
    context = {'form': form, 'product': product, 'title': f'Edit {product.name}'}
    
    if request.headers.get('HX-Request'):
        return render(request, 'dashboard/partials/product_form.html', context)
    
    return render(request, 'dashboard/product_form.html', context)


@staff_member_required
@require_POST
def dashboard_product_delete(request, pk):
    """Delete product (HTMX)."""
    product = get_object_or_404(Product, pk=pk)
    name = product.name
    product.delete()
    
    messages.success(request, f'Product "{name}" deleted successfully.')
    
    if request.headers.get('HX-Request'):
        response = HttpResponse(status=204)
        response['HX-Trigger'] = 'productDeleted'
        return response
    
    return redirect('dashboard_products')


@staff_member_required
@require_POST
def dashboard_product_toggle_stock(request, pk):
    """Quick toggle stock status (HTMX)."""
    product = get_object_or_404(Product, pk=pk)
    product.is_active = not product.is_active
    product.save()
    
    if request.headers.get('HX-Request'):
        context = {'product': product}
        return render(request, 'dashboard/partials/product_row.html', context)
    
    return redirect('dashboard_products')


@staff_member_required
@require_POST
def dashboard_product_update_stock(request, pk):
    """Quick update stock quantity (HTMX)."""
    product = get_object_or_404(Product, pk=pk)
    new_stock = request.POST.get('stock')
    
    try:
        product.stock = int(new_stock)
        product.save()
        
        if request.headers.get('HX-Request'):
            context = {'product': product}
            return render(request, 'dashboard/partials/product_row.html', context)
    except (ValueError, TypeError):
        pass
    
    return JsonResponse({'success': False}, status=400)