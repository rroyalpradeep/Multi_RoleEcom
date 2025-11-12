import random
import string
from django.core.mail import send_mail
from django.conf import settings
from .models import EmailOTP

def generate_otp(user, purpose='signup'):
    """Generate a 6-digit OTP for the given user and save it in EmailOTP."""
    otp_code = ''.join(random.choices(string.digits, k=6))
    EmailOTP.objects.create(user=user, otp=otp_code, purpose=purpose)
    return otp_code

def send_otp_email(user, purpose='signup'):
    """Generate and send OTP to user's email for given purpose."""
    otp = generate_otp(user, purpose) 
    subject = f'Your {purpose.capitalize()} OTP Code'
    message = f'Hello {user.username},\n\nYour OTP code for {purpose} is: {otp}\nIt is valid for 5 minutes.\n\nThank you.'
    from_email = settings.DEFAULT_FROM_EMAIL
    recipient_list = [user.email]
    send_mail(subject, message, from_email, recipient_list)
    return otp
