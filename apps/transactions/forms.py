from django import forms
from django.conf import settings


class TransferForm(forms.Form):
    destination_card = forms.CharField(
        max_length=16,
        min_length=16,
        widget=forms.TextInput(attrs={
            'class': 'w-full p-3 border rounded-lg',
            'placeholder': 'شماره کارت مقصد',
            'pattern': '[0-9]{16}',
            'title': 'شماره کارت باید 16 رقم باشد'
        }),
        label='شماره کارت مقصد'
    )
    
    amount = forms.IntegerField(
        min_value=settings.TRANSFER_MIN_AMOUNT,
        max_value=settings.TRANSFER_MAX_AMOUNT,
        widget=forms.NumberInput(attrs={
            'class': 'w-full p-3 border rounded-lg',
            'placeholder': 'مبلغ به ریال'
        }),
        label='مبلغ (ریال)'
    )
    
    def clean_destination_card(self):
        card = self.cleaned_data['destination_card']
        if not card.isdigit():
            raise forms.ValidationError('شماره کارت باید فقط شامل اعداد باشد')
        return card