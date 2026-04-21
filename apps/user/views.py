from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework_simplejwt.tokens import RefreshToken, AccessToken
from apps.user.models import User, UserProfile
from apps.user.services import send_welcome_email
from .serializers import RegisterSerializer, UserProfileSerializer
from apps.user import serializers
from django.contrib.auth import authenticate
from rest_framework.permissions import IsAuthenticated
from django.core.mail import send_mail
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_encode
from django.utils.encoding import force_bytes
from .serializers import ForgotPasswordSerializer,  SetNewPasswordSerializer, GoogleLoginSerializer
from django.utils.http import urlsafe_base64_decode
from django.utils.encoding import force_str
from rest_framework.permissions import AllowAny
from apps.user.permission import IsNotBlacklisted
from apps.user.models import BlacklistedAccessToken
import requests 
#-------------------------User Registeration Api View -------------------------#

class RegisterAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        serializer = RegisterSerializer(data=request.data)

        if serializer.is_valid():
            user = serializer.save()

            # default email status
            email_sent = True
            email_error = None

            try:
                send_welcome_email(user)
            except Exception as e:
                email_sent = False
                email_error = str(e)
            refresh = RefreshToken.for_user(user)

            return Response({
                "status": "success",
                "status_code": status.HTTP_201_CREATED,
                "message": "User registered successfully.",
                "email_sent": email_sent,
                "email_error": email_error,
                "tokens": {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh)
                },
                "data": {
                    # "id": user.id,
                    "email": user.email
                }
            }, status=status.HTTP_201_CREATED)

        return Response({
            "status": "error",
            "status_code": status.HTTP_400_BAD_REQUEST,
            "message": "Validation failed",
            "errors": serializer.errors
            
        }, status=status.HTTP_400_BAD_REQUEST)


#-------------------------User Login Api View -------------------------#

class LoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):
        email = request.data.get("email")
        password = request.data.get("password")

        

        user = User.objects.filter(email=email).first()

        if user is None or not user.check_password(password):
            return Response({
                "status": "error",
                "status_code": 401,
                "message": "Invalid email or password"
            }, status=401)
        
        if not user.is_active:
            user.is_active = True
            user.save()

        refresh = RefreshToken.for_user(user)

        return Response({
            "status": "success",
            "status_code": status.HTTP_200_OK,
            "message": "Login successful",
            "data": {
                "user": {
                    
                    "email": user.email,
                   
                },
                "tokens": {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh)
                }
            }
        }, status=status.HTTP_200_OK)
    

#-------------------------User Profile Api View -------------------------#

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated, IsNotBlacklisted]

    def get(self, request):
        profile, created = UserProfile.objects.get_or_create(user=request.user)
        serializer = UserProfileSerializer(profile)

        return Response({
            "status": "success",
            "status_code": status.HTTP_200_OK,
            "message": " User Update Profile successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

    
#--------------------------Forget Password Api View -------------------------#  

class ForgotPasswordAPIView(APIView):

    def post(self, request):
        serializer = ForgotPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        email = serializer.validated_data['email']
        user = User.objects.filter(email=email).first()

        if not user:
            return Response(
                {"detail": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        uid = urlsafe_base64_encode(force_bytes(user.pk))
        token = default_token_generator.make_token(user)

      
        reset_link = f"https://yourdomain.com/api/reset-password/{uid}/{token}/"

        send_mail(
            'Reset Your Password',
            f'Click this link:\n{reset_link}',
            'noreply@yourdomain.com',
            [user.email],
            fail_silently=False,
        )

        return Response({
            "status": "success",
            "status_code": status.HTTP_200_OK,
            "message": " Reset link sent to email ",
            "data": serializer.data
        }, status=status.HTTP_200_OK)
    

#--------------------------- SetNewPassword -------------------------------#

class SetNewPasswordAPIView(APIView):

    def post(self, request):

        email = request.data.get("email")
        token = request.data.get("token")
        password = request.data.get("password")
        confirm_password = request.data.get("confirm_password")

        print("REQUEST EMAIL:", email)
        print("REQUEST TOKEN:", token)

        if password != confirm_password:
            return Response({"detail": "Passwords do not match"}, status=400)

        try:
            user = User.objects.get(email=email)
        except:
            print(" USER NOT FOUND")
            return Response({"detail": "User not found"}, status=404)

        print(" USER ID:", user.id)
        print(" USER EMAIL:", user.email)

        valid = default_token_generator.check_token(user, token)
        print(" TOKEN VALID RESULT:", valid)

        if not valid:
            print(" TOKEN FAILED FOR THIS USER")
            return Response({"detail": "Invalid or expired token"}, status=400)

        user.set_password(password)
        user.save()

        print(" PASSWORD RESET SUCCESS")

        return Response({"detail": "Password reset successful"}, status=200)
    

#--------------------------------Google Login Api _________________________________#

class GoogleLoginAPIView(APIView):
    permission_classes = [AllowAny]

    def post(self, request):

        serializer = GoogleLoginSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        id_token = serializer.validated_data["id_token"]

        google_response = requests.get(
            "https://oauth2.googleapis.com/tokeninfo",
            params={"id_token": id_token}
        ).json()

        if "email" not in google_response:
            return Response(
                {"detail": "Invalid Google token"},
                status=status.HTTP_400_BAD_REQUEST
            )

        if not google_response.get("email_verified"):
            return Response(
                {"detail": "Email not verified"},
                status=status.HTTP_400_BAD_REQUEST
            )

        email = google_response["email"].lower()
        first_name = google_response.get("given_name", "")
        last_name = google_response.get("family_name", "")
        avatar = google_response.get("picture")

        user = User.objects.filter(email=email).first()

        if not user:
            user = User.objects.create(
                email=email,
                first_name=first_name,
                last_name=last_name,
            )
            user.set_unusable_password()
            user.save()

        refresh = RefreshToken.for_user(user)

        return Response({
            "status": "success",
            "message": "Google login successful",
            "data": {
                "user": {
                    "email": user.email,
                    "first_name": user.first_name,
                    "last_name": user.last_name,
                    "avatar": avatar
                },
                "tokens": {
                    "access": str(refresh.access_token),
                    "refresh": str(refresh)
                }
            }
        }, status=200)
    
#----------------------------- Logout API View ---------------------------------#

class LogoutView(APIView):
    permission_classes = [AllowAny]
    authentication_classes= []
    def post(self, request):
        refresh_token = request.data.get("refresh")
        access_token = request.headers.get("Authorization")

        if not refresh_token:
            return Response({
                "status": "error",
                "status_code": status.HTTP_400_BAD_REQUEST,
                "message": "Refresh token is required"
            }, status=status.HTTP_400_BAD_REQUEST)

        try:
            # 🔹 Refresh token blacklist
            token = RefreshToken(refresh_token)
            token.blacklist()

            # 🔹 Access token blacklist
            if access_token:
                access_token = access_token.split(" ")[1]  # Bearer token
                token_obj = AccessToken(access_token)
                jti = token_obj["jti"]

                BlacklistedAccessToken.objects.get_or_create(jti=jti)

            return Response({
                "status": "success",
                "status_code": status.HTTP_200_OK,
                "message": "Logout successful"
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({
                "status": "error",
                "status_code": status.HTTP_400_BAD_REQUEST,
                "message": f"Logout failed: {str(e)}"
            }, status=status.HTTP_400_BAD_REQUEST)
        
