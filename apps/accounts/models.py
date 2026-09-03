from django.contrib.auth.models import AbstractUser
from django.db import models

from apps.common import card_number_validator


class User(AbstractUser):
    phone_number = models.CharField(max_length=15, unique=True, blank=True, null=True)
    national_code = models.CharField(max_length=10, unique=True, blank=True, null=True)
    card_number = models.CharField(
        max_length=16,
        unique=True,
        blank=True,
        null=True,
        validators=[card_number_validator],
    )

    class Meta:
        app_label = 'accounts'
        db_table = 'users'

    def __str__(self):
        return f"{self.username} - {self.phone_number}"

    @property
    def bank_balance(self):
        """موجودی واقعی کاربر که در BankAccount نگهداری و با هر انتقال به‌روز می‌شود."""
        account = getattr(self, 'bank_account', None)
        return account.balance if account else 0
