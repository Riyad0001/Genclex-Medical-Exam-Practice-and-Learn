from django.urls import path
from .views import ForgotPasswordAPIView, LoginAPIView, RegisterAPIView, UserProfileView, SetNewPasswordAPIView,GoogleLoginAPIView, LogoutView

urlpatterns = [
    path('register/', RegisterAPIView.as_view(), name='register'),
    path('login/', LoginAPIView.as_view(), name='login'),
    path('profile/', UserProfileView.as_view(), name='user-profile'),
    path('forgot-password/', ForgotPasswordAPIView.as_view(), name='forget-password'),
    path('set-new-password/', SetNewPasswordAPIView.as_view(), name='set-new-password' ),
    path("google-login/", GoogleLoginAPIView.as_view(), name='google-login'),
    path('logout/', LogoutView.as_view(), name='logout')
]


