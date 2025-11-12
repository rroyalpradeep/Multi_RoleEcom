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
   cd Multi_Role_Ecommerce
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

4. **Apply Migrations**:
   ```bash
   cd multirole_ecommerce
   python manage.py migrate
   ```

5. **Create Superuser**:
   ```bash
   python manage.py createsuperuser
   ```

6. **Run the Server**:
   ```bash
   python manage.py runserver
   ```
   Access the app at `http://127.0.0.1:8000/`.

### Configuration
- Update `settings.py` for production (e.g., DEBUG=False, database settings, email credentials).
- Set up Razorpay keys in `settings.py`.
- Configure email settings for SMTP.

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
