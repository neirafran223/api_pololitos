from django.urls import path
from .views import forgot_password, verify_reset_token, reset_password

urlpatterns = [
    path('forgot-password', forgot_password, name='forgot-password'),
    path('verify-reset-token', verify_reset_token, name='verify-reset-token'),
    path('reset-password', reset_password, name='reset-password'),
]
