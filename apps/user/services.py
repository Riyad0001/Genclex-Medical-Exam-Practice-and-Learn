from django.core.mail import send_mail
from django.conf import settings

def send_welcome_email(user):
    send_mail(
        subject="Account Verification",
        message=f"Hi {user.first_name}, your account is created successfully!",
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=["akaakther188@gmail.com"],
        fail_silently=False,
    )

