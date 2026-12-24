# MultiRoleShop - Multi-Role E-Commerce Platform

## Project Description

MultiRoleShop is a comprehensive Django-based e-commerce platform designed to support multiple user roles: **Users** (buyers), **Vendors** (sellers), and **Admins** (platform managers). The platform enables seamless product browsing, vendor management, secure transactions, and role-based dashboards. Built with modern web technologies, it emphasizes security, scalability, and user experience.

Key highlights include OTP-based authentication, vendor verification, product approval workflows, shopping cart functionality, Razorpay integration for payments, and analytics dashboards for vendors and admins.

## Features

### User Roles and Permissions
- **Users (Buyers)**: Browse products, add to cart, place orders, view order history, manage profiles.
- **Vendors (Sellers)**: List products, manage inventory, view sales analytics, track orders.
- **Admins**: Approve/reject products, manage users, oversee platform analytics, handle orders.

### Core Functionality
- **Authentication & Security**:
  - Custom user model with role-based access.
  - OTP (One-Time Password) verification for signup and login via email.
  - Email-based password reset and account verification.
  - Secure session management with Django's authentication system.
- **Product Management**: Vendors can create, update, and delete products. Admins approve/reject listings.
- **Shopping Cart & Orders**: Add/remove items, checkout with Razorpay payment gateway, order tracking.
- **Dashboards**: Personalized dashboards for each role with analytics, order management, and user insights.
- **Search & Recommendations**: Product search, filtering, and basic recommendation system.
- **Media Handling**: Image uploads for products and user profiles.
- **Activity Logging**: Tracks product-related actions for auditing.

### Additional Features
- Responsive design with Tailwind CSS.
- Dark mode support.
- Email notifications for orders and verifications.
- Admin panel for Django's built-in admin interface.

## Tech Stack

- **Backend**: Django 5.2.7 (Python web framework)
- **Database**: SQLite (for development; can be switched to PostgreSQL/MySQL for production)
- **Frontend**: HTML, CSS, JavaScript with Tailwind CSS for styling
- **Authentication**: Django's built-in authentication system, extended with custom user model and OTP verification via email
- **Payments**: Razorpay API for secure online payments
- **Email**: SMTP (Gmail) for sending OTPs, notifications, and password resets
- **Media Storage**: Local file system (configurable for cloud storage like AWS S3)
- **Other Libraries**: Django signals for activity logging, custom template tags, etc.

## Installation

### Prerequisites
- Python 3.8+
- Django 5.2.7
- Git

### Steps
1. **Clone the Repository**:
   ```bash
   git clone https://github.com/rroyalpradeep/Multi_RoleEcom.git
   cd Multi_RoleEcom
   ```

2. **Set Up Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies**:
    ```pip install -r requirements.txt ```
   ```bash
   django==5.2.7
   asgiref==3.10.0
   certifi==2025.10.5
   charset-normalizer==3.4.3
   idna==3.10
   pillow==11.3.0
   razorpay==2.0.0
   requests==2.32.5
   sqlparse==0.5.3
   typing_extensions==4.15.0
   urllib3==2.5.0
   ```

4. **Configure the Environment** (from the repository root):
   ```bash
   cp .env.example .env
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```
   Set the generated key as `DJANGO_SECRET_KEY` in your private `.env` file.
   Use shell-safe quoting for values containing special characters.
   Load the file into the current shell before running Django:
   ```bash
   set -a
   . ./.env
   set +a
   ```
   Django reads process environment variables; it does not automatically load `.env`.

5. **Apply Migrations**:
   ```bash
   python manage.py migrate
   ```

6. **Create Superuser**:
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the Server**:
   ```bash
   python manage.py runserver
   ```
   Access the app at `http://127.0.0.1:8000/`.

### Configuration

- `DJANGO_SECRET_KEY` is required in every environment; generate a distinct key for each environment.
- Local development: set `DJANGO_DEBUG=true` and use the local hosts in the example. With SMTP credentials absent, email (including OTPs) is printed only to the local console. Online payment initiation is disabled unless both Razorpay credentials are configured.
- Production: leave `DJANGO_DEBUG` unset or set it to `false`; set `DJANGO_ALLOWED_HOSTS` to your comma-separated host names, and provide `DJANGO_SECRET_KEY`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `RAZORPAY_KEY_ID` and `RAZORPAY_KEY_SECRET` through the deployment platform's secret configuration. Missing values prevent startup. Configure `EMAIL_HOST`, `EMAIL_PORT` (STARTTLS) and optional `DEFAULT_FROM_EMAIL` as needed. Review the remaining Django deployment checklist before exposing the application.
- Never commit private `.env` files, print credentials in logs, or use production payment/email credentials for local tests.
- Credential removal from source does not revoke previously exposed credentials. Revoke/rotate the old keys and configure replacements before enabling external services. Review repository history separately.

Run the local tests after loading the development environment:
```bash
python manage.py test
```
Tests use Django's local-memory email backend and mock external payment calls.

## Usage

1. **Register/Login**: Users sign up with OTP verification. Choose role during registration.
2. **Vendors**: After admin approval, list products and manage sales.
3. **Admins**: Use Django admin or custom dashboard to manage the platform.
4. **Shopping**: Browse products, add to cart, checkout with Razorpay.
5. **Dashboards**: Access role-specific dashboards for analytics and management.

## Project Structure

```
multirole_ecommerce/
├── accounts/          # User management, authentication, profiles
├── shop/              # Product management, vendor features
├── cart/              # Shopping cart, orders, payments
├── templates/         # HTML templates
├── static/            # CSS, JS, images
├── media/             # Uploaded files
├── multirole_ecommerce/  # Project settings, URLs
├── manage.py          # Django management script
└── db.sqlite3         # Database file
```

## Contributing

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature-name`.
3. Commit changes: `git commit -m 'Add feature'`.
4. Push to branch: `git push origin feature-name`.
5. Open a pull request.

## License

This project is licensed under the MIT License. See the LICENSE file for details.

## Contact

For questions or support, contact the maintainer at [rroyalpradeep.com].
