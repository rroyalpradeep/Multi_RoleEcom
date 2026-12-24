"""Regression tests for environment-based configuration; no external services."""

import os
import secrets
import subprocess
import sys
from decimal import Decimal
from unittest.mock import patch

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import SimpleTestCase, TestCase, override_settings
from django.urls import reverse

from cart.models import CartItem
from shop.models import Product


class EnvironmentSettingsTests(SimpleTestCase):
    env_names = (
        'DJANGO_DEBUG', 'DJANGO_SECRET_KEY', 'DJANGO_ALLOWED_HOSTS',
        'EMAIL_HOST', 'EMAIL_PORT', 'EMAIL_HOST_USER', 'EMAIL_HOST_PASSWORD',
        'DEFAULT_FROM_EMAIL', 'RAZORPAY_KEY_ID', 'RAZORPAY_KEY_SECRET',
    )

    def run_settings(self, values, assertions=''):
        env = {key: value for key, value in os.environ.items() if key not in self.env_names}
        env.update(values)
        code = 'import os\nfrom multirole_ecommerce import settings as config\n' + assertions
        return subprocess.run(
            [sys.executable, '-c', code], cwd=settings.BASE_DIR, env=env,
            capture_output=True, text=True, timeout=10,
        )

    def test_local_no_external_credentials(self):
        result = self.run_settings(
            {'DJANGO_DEBUG': 'true', 'DJANGO_SECRET_KEY': secrets.token_urlsafe(48)},
            """assert config.DEBUG
assert config.SECRET_KEY == os.environ['DJANGO_SECRET_KEY']
assert 'localhost' in config.ALLOWED_HOSTS
assert config.EMAIL_BACKEND.endswith('console.EmailBackend')
assert config.DEFAULT_FROM_EMAIL == 'no-reply@example.invalid'
assert not config.RAZORPAY_KEY_ID and not config.RAZORPAY_KEY_SECRET
""",
        )
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_secret_key_is_required_even_locally(self):
        result = self.run_settings({'DJANGO_DEBUG': 'true'})
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('DJANGO_SECRET_KEY must be set', result.stderr)

    def test_partial_credentials_fail(self):
        for variable, expected_error in (
            ('EMAIL_HOST_USER', 'Both EMAIL_HOST_USER and EMAIL_HOST_PASSWORD'),
            ('EMAIL_HOST_PASSWORD', 'Both EMAIL_HOST_USER and EMAIL_HOST_PASSWORD'),
            ('RAZORPAY_KEY_ID', 'Both RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET'),
            ('RAZORPAY_KEY_SECRET', 'Both RAZORPAY_KEY_ID and RAZORPAY_KEY_SECRET'),
        ):
            with self.subTest(variable=variable):
                result = self.run_settings({
                    'DJANGO_DEBUG': 'true',
                    'DJANGO_SECRET_KEY': secrets.token_urlsafe(48),
                    variable: 'synthetic-value',
                })
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(expected_error, result.stderr)

    def test_production_requires_configuration(self):
        complete = {
            'DJANGO_SECRET_KEY': secrets.token_urlsafe(48),
            'DJANGO_ALLOWED_HOSTS': 'shop.example.invalid',
            'EMAIL_HOST_USER': 'sender@example.invalid',
            'EMAIL_HOST_PASSWORD': secrets.token_urlsafe(24),
            'RAZORPAY_KEY_ID': 'synthetic-payment-id',
            'RAZORPAY_KEY_SECRET': secrets.token_urlsafe(24),
        }
        for name in complete:
            with self.subTest(missing=name):
                result = self.run_settings({key: value for key, value in complete.items() if key != name})
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(name, result.stderr)

        result = self.run_settings(complete, """assert not config.DEBUG
assert config.ALLOWED_HOSTS == ['shop.example.invalid']
assert config.EMAIL_BACKEND.endswith('smtp.EmailBackend')
assert config.EMAIL_HOST_USER == os.environ['EMAIL_HOST_USER']
assert config.EMAIL_HOST_PASSWORD == os.environ['EMAIL_HOST_PASSWORD']
assert config.DEFAULT_FROM_EMAIL == os.environ['EMAIL_HOST_USER']
assert config.RAZORPAY_KEY_ID == os.environ['RAZORPAY_KEY_ID']
assert config.RAZORPAY_KEY_SECRET == os.environ['RAZORPAY_KEY_SECRET']
""")
        self.assertEqual(result.returncode, 0, result.stderr)


class CredentialIntegrationTests(TestCase):
    def test_public_pages_and_signup_email(self):
        for name in ('home', 'login', 'user_signup', 'product_list'):
            with self.subTest(name=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

        response = self.client.post(reverse('user_signup'), {
            'username': 'syntheticbuyer',
            'email': 'buyer@example.invalid',
            'password1': 'SyntheticTestOnly123!',
            'password2': 'SyntheticTestOnly123!',
        })
        self.assertEqual(response.status_code, 302)
        otp_messages = [message for message in mail.outbox if 'OTP Code' in message.subject]
        self.assertEqual(len(otp_messages), 1)
        self.assertEqual(otp_messages[0].to, ['buyer@example.invalid'])
        self.assertEqual(otp_messages[0].from_email, settings.DEFAULT_FROM_EMAIL)

    def set_up_cart(self):
        User = get_user_model()
        buyer = User.objects.create_user(username='buyer', email='buyer@example.invalid')
        vendor = User.objects.create_user(username='vendor', email='vendor@example.invalid', role='vendor')
        product = Product.objects.create(
            vendor=vendor, name='Test Item', description='Synthetic fixture',
            price=Decimal('10.00'), status='approved',
        )
        CartItem.objects.create(user=buyer, product=product, quantity=2)
        self.client.force_login(buyer)

    @override_settings(RAZORPAY_KEY_ID='', RAZORPAY_KEY_SECRET='')
    @patch('cart.views.razorpay.Client')
    def test_unconfigured_payment_does_not_call_provider(self, mock_client):
        self.set_up_cart()
        response = self.client.get(reverse('cart:initiate_payment'))
        self.assertRedirects(response, reverse('cart:checkout'))
        mock_client.assert_not_called()
        self.assertNotIn('razorpay_order_id', self.client.session)

    @patch('cart.views.razorpay.Client')
    def test_configured_payment_uses_keys_without_rendering_secret(self, mock_client):
        self.set_up_cart()
        fake_secret = secrets.token_urlsafe(24)
        mock_client.return_value.order.create.return_value = {'id': 'synthetic-order'}
        with override_settings(RAZORPAY_KEY_ID='synthetic-payment-id', RAZORPAY_KEY_SECRET=fake_secret):
            response = self.client.get(reverse('cart:initiate_payment'))
        self.assertEqual(response.status_code, 200)
        mock_client.assert_called_once_with(auth=('synthetic-payment-id', fake_secret))
        self.assertContains(response, 'synthetic-payment-id')
        self.assertNotContains(response, fake_secret)
        self.assertEqual(self.client.session['razorpay_order_id'], 'synthetic-order')
