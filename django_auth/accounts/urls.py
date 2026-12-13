from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('register/', views.register_view, name='register'),
    path('home/', views.home_view, name='home'),

    path('user-dashboard/', views.user_dashboard_view, name='user_dashboard'),
    path('support-dashboard/', views.support_dashboard_view, name='support_dashboard'),
    path('admin-dashboard/', views.admin_dashboard_view, name='admin_dashboard'),

    path('verify-email/', views.verify_email_view, name='verify_email'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('verify-password-reset/', views.verify_password_reset_view, name='verify_password_reset'),
    path('reset-password/', views.reset_password_view, name='reset_password'),
    path('profile/', views.profile_view, name='profile'),
    path('contact/', views.contact_view, name='contact'),
    
]