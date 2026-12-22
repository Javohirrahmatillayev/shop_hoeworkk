from decimal import Decimal

from django.contrib.auth import authenticate
from django.core import mail
from django.test import TestCase, override_settings
from django.urls import reverse

from .forms import ProductCommentForm
from .models import Category, CustomUser, Order, Product


# Tez hash: testlar parol hisoblashga vaqt ketkazmasin
@override_settings(PASSWORD_HASHERS=['django.contrib.auth.hashers.MD5PasswordHasher'])
class ShopTestCase(TestCase):
    def setUp(self):
        self.client.raise_request_exception = False
        self.user = CustomUser.objects.create_user('+998901111111', username='ali', email='ali@example.com')
        self.admin = CustomUser.objects.create_superuser('+998902222222', username='boss', email='boss@example.com')
        self.product = Product.objects.create(
            name='Phone', price=Decimal('100'), discount=15, stock=5,
            category=Category.objects.create(title='Phones'))


class RegisterTests(ShopTestCase):
    def test_visitor_cannot_register_as_admin(self):
        self.client.post(reverse('app:register'), {
            'username': 'hacker', 'email': 'h@example.com', 'phone_number': '+998903333333', 'role': 'admin',
            'password1': 'S3cret-pass', 'password2': 'S3cret-pass'})
        self.assertEqual(CustomUser.objects.get(username='hacker').role, 'user')

    def test_superuser_gets_admin_role(self):
        self.assertEqual(self.admin.role, 'admin')

    def test_blocked_user_cannot_log_in(self):
        self.user.set_password('S3cret-pass')
        self.user.save()
        login = {'phone_number': self.user.phone_number, 'password': 'S3cret-pass'}
        self.assertEqual(authenticate(None, **login), self.user)
        CustomUser.objects.filter(pk=self.user.pk).update(is_active=False)
        self.assertIsNone(authenticate(None, **login))


class OrderTests(ShopTestCase):
    def buy(self, quantity, **extra):
        response = self.client.post(reverse('app:place_order', args=[self.product.id]),
                                    {'phone': '+998901111111', 'quantity': quantity, **extra})
        self.product.refresh_from_db()
        return response

    def test_server_counts_the_price(self):
        self.client.force_login(self.user)
        self.assertEqual(self.buy(2, price='0.01').status_code, 302)
        order = Order.objects.get()
        self.assertEqual((order.price, order.user), (Decimal('170.00'), self.user))
        self.assertEqual(self.product.stock, 3)

    def test_wrong_quantity_changes_nothing(self):
        self.client.force_login(self.user)
        for quantity in ('-3', '0', 'abc', '', '6'):
            with self.subTest(quantity=quantity):
                self.assertEqual(self.buy(quantity, price='1').status_code, 302)
                self.assertEqual(self.product.stock, 5)
                self.assertEqual(Order.objects.count(), 0)

    def test_visitor_is_sent_to_login(self):
        self.assertIn('login', self.buy(1).url)
        self.assertEqual(Order.objects.count(), 0)


class PageTests(ShopTestCase):
    def test_public_pages_open(self):
        for url in (reverse('app:home'), reverse('app:product_detail', args=[self.product.id]),
                    reverse('app:login'), reverse('app:register'), reverse('app:contact_us'),
                    reverse('app:send_email')):
            with self.subTest(url=url):
                self.assertEqual(self.client.get(url).status_code, 200)

    def test_only_admin_manages_the_catalogue(self):
        urls = [reverse('app:add_category'), reverse('app:add_product'),
                reverse('app:update_product', args=[self.product.id])]
        for url in urls:
            with self.subTest(url=url):
                self.client.logout()
                response = self.client.get(url)
                self.assertEqual(response.status_code, 302)
                self.assertEqual(self.client.get(response.url).status_code, 200)
                self.client.force_login(self.user)
                self.assertIn(self.client.get(url).status_code, (302, 403))
                self.client.force_login(self.admin)
                self.assertEqual(self.client.get(url).status_code, 200)

    @override_settings(CONTACT_EMAIL='owner@example.com')
    def test_contact_form_sends_email(self):
        response = self.client.post(reverse('app:send_email'), {
            'subject': 'Hi', 'message': 'Hello', 'sender_email': 'ali@example.com'})
        self.assertEqual(response.status_code, 302)
        self.assertEqual(len(mail.outbox), 1)

    def test_comment_form_uses_its_widgets(self):
        self.assertIn('Write your comment here', str(ProductCommentForm()['comment']))
