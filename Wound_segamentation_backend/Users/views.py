import json
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate, login, logout
from .models import User, PasswordResetOTP
from rest_framework_simplejwt.tokens import RefreshToken
from django.db.models import Q
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
import json, logging, random, string
from django.http import JsonResponse
from django.contrib.auth.hashers import make_password
from django.core.mail import send_mail
from django.utils import timezone
from datetime import timedelta


logger = logging.getLogger(__name__)


# @api_view(["POST"])
# @permission_classes([AllowAny])
# def login_view(request):
#     try:
#         email = request.data.get("email")
#         password = request.data.get("password")
#         remember = request.data.get("remember", False)

#         user = authenticate(request, username=email, password=password)

#         if not user:
#             return Response(
#                 {"success": False, "message": "Invalid credentials"},
#                 status=status.HTTP_400_BAD_REQUEST
#             )

#         login(request, user)

#         if remember:
#             request.session.set_expiry(60 * 60 * 24 * 30)

#         refresh = RefreshToken.for_user(user)

#         return Response(
#             "success": True,
#             "refresh": str(refresh),
#             "access": str(refresh.access_token)
#             "user": {
#                 "id": user.id,
#                 "name": user.full_name,
#                 "email": user.email,
#                 "role": user.role
#             }
#         )

#     except Exception as error:
#         return Response(
#             {"error": "Something went wrong", "details": str(error)},
#             status=status.HTTP_500_INTERNAL_SERVER_ERROR
#         )

@api_view(["POST"])
@permission_classes([AllowAny])
def login_view(request):
    try:
        # Support both username/email fields from frontend
        email_or_username = (
            request.data.get("email")
        )
        password = request.data.get("password")
        print(email_or_username)
        print(password)
        if not email_or_username or not password:
            return Response(
                {"error": "Username/email and password required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # Try authenticating using username
        if User.objects.filter(Q(username=email_or_username)|Q(email = email_or_username)).exists():
            user = User.objects.get(Q(username=email_or_username)|Q(email = email_or_username))
            print(user)
            user = authenticate(email=user.email, password=password)
            print(user)
            if user is None:
                return Response({"error": "Invalid credentials"}, status=status.HTTP_401_UNAUTHORIZED)

            refresh = RefreshToken.for_user(user)

            return Response(
                {
                    "message": "Login successful",
                    "refresh": str(refresh),
                    "access": str(refresh.access_token),
                    "user": {
                        "id": user.id,
                        "username": user.username,
                        "email": user.email,
                        "full_name": user.full_name,     
                    }
                },
                status=status.HTTP_200_OK
        )
        else:
            return Response(
                {
                    'message': 'User Dosenot Exist'
                },
                status = status.HTTP_401_UNAUTHORIZED
            )

    except Exception as e:
        logger.error(f"Login error: {str(e)}")
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(["POST"])
@permission_classes([AllowAny])
def register_view(request):
    try:
        print('shreya')
        user = User.objects.create_user(
            username=request.data.get("username"),
            email=request.data.get("email"),
            password=request.data.get("password"),
            full_name=request.data.get("full_name")
        )

        user.role = "Clinical Researcher"
        user.save()

        return Response({
            "success": True,
            "message": "User registered successfully"
        })

    except Exception as error:
        return Response(
            {"success": False, "message": str(error)},
            status=status.HTTP_400_BAD_REQUEST
        )

@api_view(["POST"])
@permission_classes([AllowAny])
def forgot_password_view(request):
    try:
        email = request.data.get("email")

        user = User.objects.filter(email=email).first()
        if not user:
            return Response(
                {"success": False, "message": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        user.generate_reset_token()

        return Response({
            "success": True,
            "message": "Reset code sent"
        })

    except Exception as error:
        return Response(
            {"error": "Something went wrong", "details": str(error)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(["POST"])
@permission_classes([AllowAny])
def verify_otp_view(request):
    try:
        email = request.data.get("email")
        otp = request.data.get("otp")

        user = User.objects.filter(email=email).first()
        if not user:
            return Response(
                {"success": False, "message": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if user.reset_token == otp and user.is_reset_token_valid():
            return Response({
                "success": True,
                "message": "OTP verified"
            })

        return Response(
            {"success": False, "message": "Invalid or expired OTP"},
            status=status.HTTP_400_BAD_REQUEST
        )

    except Exception as error:
        return Response(
            {"error": "Something went wrong", "details": str(error)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(["POST"])
@permission_classes([AllowAny])
def reset_password_view(request):
    try:
        email = request.data.get("email")
        new_password = request.data.get("newPassword")

        user = User.objects.filter(email=email).first()
        if not user:
            return Response(
                {"success": False, "message": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        if not user.is_reset_token_valid():
            return Response(
                {"success": False, "message": "Invalid or expired token"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.reset_token = None
        user.reset_token_expires = None
        user.save()

        return Response({
            "success": True,
            "message": "Password reset successfully"
        })

    except Exception as error:
        return Response(
            {"error": "Something went wrong", "details": str(error)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def dashboard_view(request):
    try:
        user = request.user

        stats = [
            {"icon": "🩹", "label": "Total Wounds", "value": "2,847"},
            {"icon": "✅", "label": "Segmented", "value": "2,341"},
        ]

        return Response({
            "user": {
                "id": user.id,
                "name": user.full_name,
                "email": user.email,
                "role": user.role
            },
            "stats": stats
        })

    except Exception as error:
        return Response(
            {"error": "Something went wrong", "details": str(error)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@api_view(["POST"])
@permission_classes([IsAuthenticated])
def logout_view(request):
    try:
        logout(request)
        return Response({
            "success": True,
            "message": "Logged out successfully"
        })

    except Exception as error:
        return Response(
            {"error": "Something went wrong", "details": str(error)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

@csrf_exempt
@require_POST
def reset_password(request):
    try:
        logger.info(f"Raw request body: {request.body.decode('utf-8')}")
        data = json.loads(request.body.decode('utf-8'))

        # Email must come from the request body
        email = data.get("Email") or data.get("email", "").strip()
        new_password = data.get("newPassword", "").strip()
        confirm_password = data.get("confirmPassword", "").strip()

        # Validate required fields
        if not email or not new_password or not confirm_password:
            return JsonResponse({'error': 'Email, new password and confirm password are required.'}, status=400)

        # Password match check
        if new_password != confirm_password:
            return JsonResponse({'error': 'Passwords do not match.'}, status=400)

        # Check if user exists
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            return JsonResponse({'error': 'User with this email does not exist.'}, status=404)

        # Update password
        user.password = make_password(new_password)
        user.save(update_fields=['password'])

        logger.info(f"Password updated successfully for user: {email}")
        return JsonResponse({'message': 'Password updated successfully!'}, status=200)

    except json.JSONDecodeError:
        return JsonResponse({'error': 'Invalid JSON format.'}, status=400)
    except Exception as e:
        logger.error(f"❌ Error during password reset: {str(e)}")
        return JsonResponse({'error': str(e)}, status=500)

@api_view(['POST'])
@permission_classes([AllowAny])
def request_otp(request):
    email = request.data.get("email")
    if not email:
        return Response({"message": "Email is required"}, status=status.HTTP_400_BAD_REQUEST)
    user = User.objects.filter(email=email).first()
    if not user:
        return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)
    # Delete any previous OTP for the same email
    PasswordResetOTP.objects.filter(email=email).delete()
    # Generate new 6-digit OTP
    otp = ''.join(random.choices(string.digits, k=6))
    # Save OTP
    PasswordResetOTP.objects.create(email=email, otp=otp)
    # Send OTP via email
    send_mail(
        subject="Your OTP Code",
        message=f"Your OTP is {otp}. It is valid for 60 seconds.",
        from_email="info@newtechspot.in",
        recipient_list=[email],
        fail_silently=False,
    )
    return Response({"message": "OTP sent successfully to your email"}, status=status.HTTP_200_OK)


#verify otp 

@api_view(['POST'])
@permission_classes([AllowAny])
def verify_otp(request):
    email = request.data.get("email")
    otp = request.data.get("otp")
    if not email or not otp:
        return Response({"message": "Email and OTP are required"}, status=status.HTTP_400_BAD_REQUEST)
    otp_entry = PasswordResetOTP.objects.filter(email=email, otp=otp).order_by('-created_at').first()
    if not otp_entry:
        return Response({"message": "Invalid OTP"}, status=status.HTTP_400_BAD_REQUEST)
    if otp_entry.is_expired():
        otp_entry.delete()
        return Response({"message": "OTP expired, please request a new one"}, status=status.HTTP_400_BAD_REQUEST)
    return Response({"message": "OTP verified successfully"}, status=status.HTTP_200_OK)


# verify otp and reset password (working)

@api_view(["POST"])
@permission_classes([AllowAny])
def verify_otp_and_reset_password(request):
    """Verify OTP and reset password"""
    email = request.data.get("Email")
    otp = request.data.get("otp")
    new_password = request.data.get("newPassword")

    if not email or not otp or not new_password:
        return Response({"message": "Email, OTP and New Password are required"}, status=status.HTTP_400_BAD_REQUEST)

    otp_entry = PasswordResetOTP.objects.filter(email=email, otp=otp).order_by('-created_at').first()

    if not otp_entry:
        return Response({"message": "Invalid OTP"}, status=status.HTTP_400_BAD_REQUEST)

    # Check expiration (valid for 10 minutes)
    if timezone.now() > otp_entry.created_at + timedelta(minutes=10):
        otp_entry.delete()
        return Response({"message": "OTP expired, please request a new one"}, status=status.HTTP_400_BAD_REQUEST)

    user = User.objects.filter(email=email).first()
    if not user:
        return Response({"message": "User not found"}, status=status.HTTP_404_NOT_FOUND)

    # Reset password
    user.password = make_password(new_password)
    user.save(update_fields=["password"])

    # Delete used OTP
    otp_entry.delete()

    return Response({"message": "Password reset successfully"}, status=status.HTTP_200_OK)