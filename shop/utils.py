from .models import Product, ProductRecommendation
from django.db.models import Count

def generate_recommendations_for_user(user):
    if not user.is_authenticated:
        return

    ProductRecommendation.objects.filter(user=user).delete()

    popular_products = (
        Product.objects.filter(is_approved=True, vendor__is_verified=True)
        .annotate(num_views=Count('activitylog'))
        .order_by('-num_views')[:10]
    )

    for product in popular_products:
        ProductRecommendation.objects.create(
            user=user,
            product=product,
            score=product.num_views or 0
        )
