from django.urls import path
from . import views
from .views import send_request_message, my_requests_view,close_support_request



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

    path('create-request/', views.create_support_request, name='create_support_request'),
    path('my-requests/', views.my_requests_view, name='my_requests'),
    path('respond-to-request/<int:request_id>/',views.respond_to_request,name='respond_to_request'),
    path('manage-users/', views.manage_users_view, name='manage_users'),
    path('toggle-user-status/<int:profile_id>/',views.toggle_user_status,name='toggle_user_status'),
    path('change-user-role/<int:profile_id>/',views.change_user_role,name='change_user_role'),
    path('reports/', views.reports_view, name='reports'),
    path('add-user/', views.add_user_view, name='add_user'),
    path(
    'send-request-message/<int:request_id>/',
    send_request_message,
    name='send_request_message'),

    path(
    'close-support-request/<int:request_id>/',
    close_support_request,
    name='close_support_request'
),
]