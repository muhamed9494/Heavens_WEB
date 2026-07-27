"""
Context processors for Heaven Candles store.
"""
from .models import Cart


def cart_context(request):
    """Add cart to all templates."""
    cart = None
    cart_count = 0
    
    if request.user.is_authenticated:
        cart, _ = Cart.objects.get_or_create(user=request.user)
    else:
        session_key = request.session.session_key
        if not session_key:
            request.session.create()
            session_key = request.session.session_key
        cart, _ = Cart.objects.get_or_create(session_key=session_key)
    
    if cart:
        cart_count = cart.total_items
    
    return {
        'cart': cart,
        'cart_count': cart_count,
    }