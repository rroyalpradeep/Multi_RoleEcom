from django.urls import path
from . import views
from django.contrib.auth import views as auth_views
urlpatterns = [
    # Signup routes
    path('signup/user/', views.user_signup, name='user_signup'),
    path('signup/vendor/', views.vendor_signup, name='vendor_signup'),
     path('profile/', views.profile_view, name='profile'),

    # Login & Logout
    path("login/", views.login_view, name="login"),
    path("logout/", views.logout_view, name="logout"),

    # Dashboards
    path('dashboard/user/', views.user_dashboard, name='user_dashboard'),
    path('dashboard/vendor/', views.vendor_dashboard, name='vendor_dashboard'),
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),

    #password reset
    path('password_reset/', auth_views.PasswordResetView.as_view(template_name='accounts/password_reset.html'), name='password_reset'),
    path('password_reset_done/', auth_views.PasswordResetDoneView.as_view(template_name='accounts/password_reset_done.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='accounts/password_reset_confirm.html'), name='password_reset_confirm'),
    path('reset/done/', auth_views.PasswordResetCompleteView.as_view(template_name='accounts/password_reset_complete.html'), name='password_reset_complete'),

    #Verify OTP
    path('verify-otp/<int:user_id>/<str:purpose>/', views.verify_otp, name='verify_otp'),
    path('resend-otp/<int:user_id>/<str:purpose>/', views.resend_otp, name='resend_otp'),
    path('analytics/', views.analytics_dashboard, name='analytics'),
    path('vendor-analytics/', views.vendor_analytics, name='vendor_analytics'),
    path('admin/manage-users/', views.manage_users, name='manage_users'),
]