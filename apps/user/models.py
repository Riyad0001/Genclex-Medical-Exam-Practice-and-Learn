import uuid
from django.db import models
from django.utils import timezone
from django.conf import settings

from django.contrib.auth.models import (
    AbstractBaseUser, PermissionsMixin, BaseUserManager
)


from django.contrib.auth.base_user import BaseUserManager

class UserManager(BaseUserManager):

    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")

        email = self.normalize_email(email)

        if User.objects.filter(email=email).exists():
            raise ValueError("Email already exists")

        user = self.model(
            email=email,
            **extra_fields
        )
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault("is_staff", True)
        extra_fields.setdefault("is_superuser", True)

        if not extra_fields["is_staff"]:
            raise ValueError("Superuser must have is_staff=True")
        if not extra_fields["is_superuser"]:
            raise ValueError("Superuser must have is_superuser=True")

        return self.create_user(email, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    """Custom user model with soft delete support."""
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True, max_length=255)
    first_name = models.CharField(max_length=50, blank=True)
    last_name = models.CharField(max_length=50, blank=True)
    is_active = models.BooleanField(default=True)
    is_staff = models.BooleanField(default=False)
    date_joined = models.DateTimeField(default=timezone.now)

    # password = models.CharField(max_length=128, blank = True, null=True)  # Inherited from AbstractBaseUser

    objects = UserManager()
    # all_objects = BaseUserManager()
    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = []

    class Meta:
        ordering = ["-date_joined"]

    def __str__(self):
        return self.email


#--------------------- Access Token Blacklist -----------------#
class BlacklistedAccessToken(models.Model):
    jti = models.CharField(max_length=255, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)


#------------------- USER PROFILE --------------------#

class UserProfile(models.Model):

    PROGRAM_CHOICES = [
        ("bsn", "BSN (Bachelor of Science in Nursing)"),
        ("adn", "ADN (Associate Degree in Nursing)"),
        ("lpn", "LPN/LVN Program"),
        ("absn", "Accelerated BSN (ABSN)"),
        ("msn", "MSN / Graduate Entry"),
        ("rn_bsn", "RN-to-BSN Bridge"),
        ("nclex", "Already Licensed RN (Repeat NCLEX)"),
    ]

    COUNTRY_CHOICES = [
        ("alabama", "Alabama"),
        ("california", "California"),
        ("florida", "Florida"),
        ("georgia", "Georgia"),
        ("illinois", "Illinois"),
        ("new_york", "New York"),
        ("north_carolina", "North Carolina"),
        ("ohio", "Ohio"),
        ("texas", "Texas"),
        ("virginia", "Virginia"),
        ("washington", "Washington"),
        ("other_us", "Other US State"),
        ("international", "International Student"),
        ("canada", "Canada"),
        ("philippines", "Philippines"),
    ]

    ABOUT_US_CHOICES = [
        ("google", "Google Search"),
        ("instagram", "Instagram"),
        ("tiktok", "TikTok"),
        ("youtube", "YouTube"),
        ("facebook", "Facebook"),
        ("x", "X"),
        ("reddit", "Reddit (r/nursing)"),
        ("friend", "Friend or Classmate"),
        ("professor", "Professor / Instructor"),
        ("clinical", "Clinical Instructor"),
        ("website", "Nursing School Website"),
        ("podcast", "Podcast"),
        ("linkedin", "LinkedIn"),
        ("other", "Other"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    program = models.CharField(max_length=100, choices=PROGRAM_CHOICES, blank=True)
    country = models.CharField(max_length=100, choices=COUNTRY_CHOICES, blank=True)
    about_us = models.CharField(max_length=100, choices=ABOUT_US_CHOICES, blank=True)
    university = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f"{self.user.email} Profile"

    