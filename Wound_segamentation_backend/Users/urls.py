from django.urls import path
from Users.views import login_view, register_view, forgot_password_view, verify_otp_view, reset_password_view, dashboard_view,logout_view, reset_password, request_otp,verify_otp, verify_otp_and_reset_password

urlpatterns = [
    path('login_view/', login_view, name='login_view'),
    path('register_view/', register_view, name='register_view'),
    path('forgot_password_view/', forgot_password_view, name='forgot_password_view'),
    path('verify_otp_view/', verify_otp_view, name='verify_otp_view'),
    path('reset_password_view/', reset_password_view, name='reset_password_view'),
    path('dashboard/', dashboard_view, name='dashboard'),
    path('logout_view/', logout_view, name='logout_view'),
    path('reset_password/', reset_password, name='reset_password'),
    path('request_otp/', request_otp, name='request_otp'),
    path('verify_otp/', verify_otp, name='verify_otp'),
    path('verify_otp_and_reset_password/', verify_otp_and_reset_password, name='verify_otp_and_reset_password')
]