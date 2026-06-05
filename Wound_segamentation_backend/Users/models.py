from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
import uuid
from datetime import timedelta

class User(AbstractUser):
    full_name = models.CharField(max_length=255)
    role = models.CharField(max_length=100, default='Clinical Researcher')
    email = models.EmailField(unique=True)
    username = models.CharField(max_length=150, unique=True)

    # For forgot password
    reset_token = models.CharField(max_length=255, blank=True, null=True)
    reset_token_expires = models.DateTimeField(blank=True, null=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username', 'full_name']

    def __str__(self):
        return self.email

    def generate_reset_token(self):
        import random
        self.reset_token = str(random.randint(100000, 999999))
        self.reset_token_expires = timezone.now() + timezone.timedelta(hours=1)
        self.save()
        return self.reset_token

    def is_reset_token_valid(self):
        return self.reset_token and self.reset_token_expires > timezone.now()
    
class PasswordResetOTP(models.Model):
    email = models.EmailField()
    otp = models.CharField(max_length=6)
    created_at = models.DateTimeField(auto_now_add=True)

    def is_expired(self):
        # return timezone.now() > self.created_at + datetime.timedelta(seconds=60)
        return timezone.now() > self.created_at + timedelta(seconds=60)

    def __str__(self):
        return f"{self.email} - {self.otp}"
