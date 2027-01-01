from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.test import Client, TestCase, override_settings
from django.urls import reverse


@override_settings(VESNA_ACCOUNTS_ENABLED=True)
class AccountFlowTests(TestCase):
    password = "Vesna-test-mountain-river-7521"

    def setUp(self):
        cache.clear()
        self.users = get_user_model()

    def test_csrf_signup_session_and_logout(self):
        client = Client(enforce_csrf_checks=True)
        url = reverse("accounts:signup")
        data = {"username": "Arya_25", "password1": self.password, "password2": self.password}
        self.assertEqual(client.post(url, data).status_code, 403)
        page = client.get(url)
        self.assertContains(page, "Hisob ochish")
        data["csrfmiddlewaretoken"] = client.cookies["csrftoken"].value
        self.assertRedirects(client.post(url, data), reverse("accounts:home"))
        user = self.users.objects.get(username="arya_25")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)
        self.assertFalse(user.email)
        self.assertTrue(user.check_password(self.password))
        home = client.get(reverse("accounts:home"))
        self.assertContains(home, "arya_25")
        self.assertNotContains(home, "Hisoblarni boshqarish")
        self.assertIn("no-store", home.headers["Cache-Control"])
        self.assertNotEqual(client.get(reverse("accounts:logout")).status_code, 200)
        token = client.cookies["csrftoken"].value
        self.assertRedirects(client.post(reverse("accounts:logout"), {
            "csrfmiddlewaretoken": token
        }), reverse("accounts:login"))

    def test_admin_views_and_manages_standard_account(self):
        user = self.users.objects.create_user("cloud_1", password=self.password)
        self.users.objects.create_superuser("vesna_test_admin", password=self.password)
        manage = reverse("admin:auth_user_changelist")
        edit = reverse("admin:auth_user_change", args=[user.pk])
        self.client.force_login(user)
        self.assertEqual(self.client.get(manage).status_code, 302)
        priv = Client()
        self.assertTrue(priv.login(username="vesna_test_admin", password=self.password))
        self.assertContains(priv.get(reverse("accounts:home")), manage)
        self.assertContains(priv.get(manage), "cloud_1")
        self.assertContains(priv.get(edit), "cloud_1")
        self.assertRedirects(priv.post(edit, {
            "username": user.username, "password": user.password,
            "date_joined_0": user.date_joined.date().isoformat(),
            "date_joined_1": "12:00:00", "_save": "Saqlash"
        }), manage)
        user.refresh_from_db()
        self.assertFalse(user.is_active)
        self.assertFalse(Client().login(username=user.username, password=self.password))

    def test_existing_and_reserved_names_rejected(self):
        self.users.objects.create_user("penguin_6", password=self.password)
        for name in ["PENGUIN_6", "admin", "a@b.com"]:
            response = self.client.post(reverse("accounts:signup"), {
                "username": name, "password1": self.password, "password2": self.password,
                "is_staff": True, "is_superuser": True,
            })
            self.assertEqual(response.status_code, 200)
        self.assertEqual(self.users.objects.count(), 1)

    def test_login_uses_throttle_and_rejects_external_return(self):
        self.users.objects.create_user("penguin_6", password=self.password)
        path = reverse("accounts:login")
        self.assertContains(self.client.get(path), "Taxallus")
        for _ in range(12):
            result = self.client.post(path, {"username": "absent", "password": "wrong"})
            self.assertEqual(result.status_code, 200)
        self.assertEqual(self.client.post(path, {"username": "absent", "password": "wrong"}).status_code, 429)
        response = self.client.post(path, {"username": "penguin_6", "password": self.password,
                                           "next": "https://example.invalid/"})
        self.assertRedirects(response, reverse("accounts:home"))

    @override_settings(VESNA_ACCOUNTS_ENABLED=False)
    def test_disabled_django_does_not_allow_account_creation(self):
        self.assertEqual(self.client.get(reverse("accounts:signup")).status_code, 404)
        self.assertEqual(self.client.get(reverse("accounts:login")).status_code, 404)
