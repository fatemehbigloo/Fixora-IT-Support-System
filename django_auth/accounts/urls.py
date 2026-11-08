from django.urls import path
from . import views

urlpatterns = [
    path('', views.index_view, name='index'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('home/', views.home_view, name='home'),
    path('verify-email/', views.verify_email_view, name='verify_email'),
    path('forgot-password/', views.forgot_password_view, name='forgot_password'),
    path('verify-password-reset/',views.verify_password_reset_view,name='verify_password_reset'),
    path('reset-password/',views.reset_password_view,name='reset_password'),
]