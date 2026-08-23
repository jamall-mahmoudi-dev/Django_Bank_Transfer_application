
from django.db import models
from django.conf import settings
from django.utils.translation import gettext_lazy as _

class Transaction(models.Model):
    STATUS_CHOICES = [
        ('pending', _('در انتظار')),
        ('success', _('موفق')),
        ('failed', _('ناموفق')),
        ('reversed', _('برگشت خورده')),
    ]
    
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='transactions')
    tracking_code = models.CharField(max_length=50, unique=True, verbose_name=_('کد پیگیری'))
    source_card = models.CharField(max_length=16, verbose_name=_('کارت مبدأ'))
    destination_card = models.CharField(max_length=16, verbose_name=_('کارت مقصد'))
    amount = models.DecimalField(max_digits=15, decimal_places=0, verbose_name=_('مبلغ (ریال)'))
    fee = models.DecimalField(max_digits=15, decimal_places=0, default=5000, verbose_name=_('کارمزد (ریال)'))
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending', verbose_name=_('وضعیت'))
    bank_reference = models.CharField(max_length=100, blank=True, verbose_name=_('مرجع بانک'))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_('تاریخ ایجاد'))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_('تاریخ بروزرسانی'))
    
    class Meta:
        verbose_name = _('تراکنش')
        verbose_name_plural = _('تراکنش‌ها')
        ordering = ['-created_at']
    
    def __str__(self):
        return _('%(tracking_code)s - %(amount)s ریال') % {'tracking_code': self.tracking_code,'amount': self.amount,}