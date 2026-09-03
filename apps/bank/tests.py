from decimal import Decimal

from django.conf import settings
from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .api import BankAPI
from .models import BankAccount

User = get_user_model()

SOURCE_CARD = '1' * 16
DEST_CARD = '2' * 16


class BankAPITests(TestCase):
    def setUp(self):
        self.api = BankAPI()
        self.source = BankAccount.objects.create(card_number=SOURCE_CARD, balance=1_000_000)
        self.destination = BankAccount.objects.create(card_number=DEST_CARD, balance=0)

    def test_transfer_moves_amount_and_charges_fee(self):
        result = self.api.transfer(SOURCE_CARD, DEST_CARD, 100_000)

        self.assertTrue(result['success'])
        self.source.refresh_from_db()
        self.destination.refresh_from_db()
        self.assertEqual(self.source.balance, Decimal(1_000_000 - 100_000) - settings.TRANSFER_FEE)
        self.assertEqual(self.destination.balance, Decimal(100_000))

    def test_transfer_rejects_insufficient_balance(self):
        result = self.api.transfer(SOURCE_CARD, DEST_CARD, 1_000_000)

        self.assertFalse(result['success'])
        self.source.refresh_from_db()
        self.destination.refresh_from_db()
        self.assertEqual(self.source.balance, Decimal(1_000_000))
        self.assertEqual(self.destination.balance, Decimal(0))

    def test_transfer_rejects_same_card(self):
        self.assertFalse(self.api.transfer(SOURCE_CARD, SOURCE_CARD, 50_000)['success'])

    def test_transfer_rejects_unknown_destination(self):
        result = self.api.transfer(SOURCE_CARD, '9' * 16, 50_000)

        self.assertFalse(result['success'])
        self.source.refresh_from_db()
        self.assertEqual(self.source.balance, Decimal(1_000_000))


class BankApiViewTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='ali', password='Str0ngPass!234', card_number=SOURCE_CARD
        )
        self.attacker = User.objects.create_user(
            username='mehdi', password='Str0ngPass!234', card_number=DEST_CARD
        )
        BankAccount.objects.filter(card_number=SOURCE_CARD).update(balance=1_000_000)

    def test_transfer_always_uses_the_card_of_the_logged_in_user(self):
        self.client.force_login(self.attacker)

        response = self.client.post(
            reverse('bank:api_transfer'),
            data={'destination_card': SOURCE_CARD, 'amount': 50_000},
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            BankAccount.objects.get(card_number=SOURCE_CARD).balance, Decimal(1_000_000)
        )

    def test_check_balance_returns_own_card_only(self):
        self.client.force_login(self.user)

        response = self.client.post(reverse('bank:api_check_balance'))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['card_number'], SOURCE_CARD)

    def test_create_account_is_staff_only(self):
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('bank:api_create_account'),
            data={'card_number': '9' * 16, 'initial_balance': 10 ** 9},
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 302)
        self.assertFalse(BankAccount.objects.filter(card_number='9' * 16).exists())

    def test_endpoints_require_login(self):
        response = self.client.post(reverse('bank:api_transfer'), data='{}', content_type='application/json')

        self.assertEqual(response.status_code, 302)
