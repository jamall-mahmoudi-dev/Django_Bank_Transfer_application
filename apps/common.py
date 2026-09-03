from django.conf import settings
from django.core.validators import RegexValidator

card_number_validator = RegexValidator(
    regex=r'^\d{16}$',
    message='شماره کارت باید دقیقاً ۱۶ رقم باشد.',
)


def default_transfer_fee():
    return settings.TRANSFER_FEE
