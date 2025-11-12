from django.dispatch import receiver
from django.core.mail import send_mail
from django.conf import settings
from django.apps import apps
from django.db.models.signals import post_save, post_delete
from django.contrib.auth.models import User
from .models import Product, ActivityLog


@receiver(post_save, sender=Product)
def product_activity_logger(sender, instance, created, **kwargs):
    if created:
        ActivityLog.objects.create(
            user=instance.vendor,
            action='CREATE',
            product=instance,
            description=f"Product '{instance.name}' created."
        )
    else:
        ActivityLog.objects.create(
            user=instance.vendor,
            action='UPDATE',
            product=instance,
            description=f"Product '{instance.name}' updated."
        )

@receiver(post_delete, sender=Product)
def product_delete_logger(sender, instance, **kwargs):
    ActivityLog.objects.create(
        user=instance.vendor,
        action='DELETE',
        product=None,
        description=f"Product '{instance.name}' deleted."
    )

@receiver(post_save)
def order_notifications(sender, instance, created, **kwargs):
    """
    Handles email notifications for order creation and updates.
    Uses dynamic model loading to avoid circular imports.
    """
    Order = apps.get_model('shop', 'Order') 

    if sender != Order:
        return

    if created:
        try:
            send_mail(
                subject="Order Placed Successfully",
                message=f"Hi {instance.user.username},\n\nYour order #{instance.id} has been placed successfully!",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[instance.user.email],
                fail_silently=True,
            )

            vendor_email = instance.product.vendor.email
            send_mail(
                subject="New Order Received",
                message=f"Hi {instance.product.vendor.username},\n\nYou have received a new order #{instance.id}. Please process it soon.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[vendor_email],
                fail_silently=True,
            )
        except Exception as e:
            print("Email send error:", e)

    else:
        try:
            send_mail(
                subject=f"Order #{instance.id} Status Update",
                message=f"Hi {instance.user.username},\n\nYour order status is now: {instance.status}.",
                from_email=settings.DEFAULT_FROM_EMAIL,
                recipient_list=[instance.user.email],
                fail_silently=True,
            )
        except Exception as e:
            print("Email send error:", e)
