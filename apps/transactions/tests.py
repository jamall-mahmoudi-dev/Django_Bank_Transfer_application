from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from apps.bank.models import BankAccount

from .models import Transaction

User = get_user_model()

SOURCE_CARD = '1' * 16
DEST_CARD = '2' * 16


class TransferViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='ali', password='Str0ngPass!234', card_number=SOURCE_CARD
        )
        BankAccount.objects.filter(card_number=SOURCE_CARD).update(balance=1_000_000)
        BankAccount.objects.create(card_number=DEST_CARD, balance=0)
        self.client.force_login(self.user)

    def test_successful_transfer_records_transaction_and_moves_money(self):
        response = self.client.post(
            reverse('transactions:new'), {'destination_card': DEST_CARD, 'amount': 100_000}
        )

        transaction = Transaction.objects.get()
        self.assertEqual(transaction.status, 'success')
        self.assertEqual(transaction.fee, settings.TRANSFER_FEE)
        self.assertRedirects(
            response, reverse('transactions:success', args=[transaction.tracking_code])
        )
        self.assertEqual(
            BankAccount.objects.get(card_number=DEST_CARD).balance, Decimal(100_000)
        )

    def test_failed_transfer_is_recorded_and_leaves_balances_untouched(self):
        self.client.post(
            reverse('transactions:new'), {'destination_card': DEST_CARD, 'amount': 5_000_000}
        )

        self.assertEqual(Transaction.objects.get().status, 'failed')
        self.assertEqual(
            BankAccount.objects.get(card_number=SOURCE_CARD).balance, Decimal(1_000_000)
        )

    def test_transfer_to_own_card_is_rejected(self):
        self.client.post(
            reverse('transactions:new'), {'destination_card': SOURCE_CARD, 'amount': 50_000}
        )

        self.assertFalse(Transaction.objects.exists())

    def test_user_cannot_open_another_users_transaction(self):
        other = User.objects.create_user(
            username='mehdi', password='Str0ngPass!234', card_number=DEST_CARD
        )
        transaction = Transaction.objects.create(
            user=other,
            tracking_code='abc123',
            source_card=DEST_CARD,
            destination_card=SOURCE_CARD,
            amount=10_000,
            status='success',
        )

        response = self.client.get(reverse('transactions:detail', args=[transaction.pk]))

        self.assertEqual(response.status_code, 404)


class RegistrationTests(TestCase):
    def test_registration_creates_bank_account_with_initial_balance(self):
        response = self.client.post(
            reverse('accounts:register'),
            {
                'username': 'ali',
                'phone_number': '09123456789',
                'card_number': SOURCE_CARD,
                'initial_balance': 1_000_000,
                'password1': 'Str0ngPass!234',
                'password2': 'Str0ngPass!234',
            },
        )

        self.assertRedirects(response, reverse('dashboard:home'))
        self.assertEqual(
            BankAccount.objects.get(card_number=SOURCE_CARD).balance, Decimal(1_000_000)
        )

    def test_duplicate_card_number_is_rejected(self):
        User.objects.create_user(
            username='mehdi', password='Str0ngPass!234', card_number=SOURCE_CARD
        )

        self.client.post(
            reverse('accounts:register'),
            {
                'username': 'ali',
                'phone_number': '09123456789',
                'card_number': SOURCE_CARD,
                'password1': 'Str0ngPass!234',
                'password2': 'Str0ngPass!234',
            },
        )

        self.assertFalse(User.objects.filter(username='ali').exists())
