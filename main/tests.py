from django.test import TestCase, Client
from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.db import IntegrityError, transaction
from .models import SupportRequest, SupportCategory, RequestAccess
from .services import get_request_for_user

class AccessTests(TestCase):
    def setUp(self):
        U = get_user_model()
        self.a = U.objects.create_user("alice_test", password="A-Strong-Password-2026!")
        self.b = U.objects.create_user("bob_test", password="B-Strong-Password-2026!")
        self.cat = SupportCategory.objects.get(slug="device")
        self.item = SupportRequest.objects.create(owner=self.a, category=self.cat, title="Приватное обращение", message="Приватное описание обращения пользователя.", name="Алиса", email="a@example.com")
    def test_owner_and_idor(self):
        self.client.force_login(self.a)
        self.assertEqual(self.client.get(f"/requests/{self.item.pk}/").status_code,200)
        self.client.force_login(self.b)
        self.assertEqual(self.client.get(f"/requests/{self.item.pk}/").status_code,404)
        self.assertNotContains(self.client.get("/my-requests/"),self.item.title)
    def test_grant_revoke_and_edit(self):
        grant=RequestAccess.objects.create(request=self.item,user=self.b)
        self.client.force_login(self.b)
        self.assertEqual(self.client.get(f"/requests/{self.item.pk}/").status_code,200)
        self.assertIsNone(get_request_for_user(self.item.pk,self.b,edit=True))
        grant.can_edit=True;grant.save()
        self.assertIsNotNone(get_request_for_user(self.item.pk,self.b,edit=True))
        grant.delete()
        self.assertEqual(self.client.get(f"/requests/{self.item.pk}/").status_code,404)
    def test_grant_unique(self):
        RequestAccess.objects.create(request=self.item,user=self.b)
        with self.assertRaises(IntegrityError),transaction.atomic():
            RequestAccess.objects.create(request=self.item,user=self.b)
    def test_guests(self):
        for url in ["/my-requests/","/contact/",f"/requests/{self.item.pk}/"]:
            self.assertEqual(self.client.get(url).status_code,302)
    def test_create_assigns_owner(self):
        self.client.force_login(self.a)
        data=dict(title="Новое обращение",category=self.cat.pk,status="pub",name="Алиса",email="a@example.com",message="Полное описание проблемы системы доступа.",owner=self.b.pk)
        self.assertRedirects(self.client.post("/contact/",data),"/contact/success/")
        self.assertEqual(SupportRequest.objects.get(title=data["title"]).owner,self.a)
        self.client.get("/contact/success/")
        self.assertEqual(SupportRequest.objects.filter(title=data["title"]).count(),1)
    def test_registration_logout_and_redirect(self):
        data=dict(username="new_user",email="new@example.com",password1="New-Strong-Password-2026!",password2="New-Strong-Password-2026!")
        self.assertRedirects(self.client.post("/accounts/register/",data),"/my-requests/")
        self.assertTrue(get_user_model().objects.get(username="new_user").registered_at)
        self.assertEqual(self.client.get("/accounts/logout/").status_code,405)
        self.assertRedirects(self.client.post("/accounts/logout/"),"/accounts/login/")
        response=self.client.post("/accounts/login/?next=https://evil.example/",dict(username="new_user",password=data["password1"]))
        self.assertEqual(response.url,"/my-requests/")
    def test_csrf_logout(self):
        c=Client(enforce_csrf_checks=True);c.force_login(self.a)
        self.assertEqual(c.post("/accounts/logout/").status_code,403)
    def test_axes(self):
        for i in range(5):
            response=self.client.post("/accounts/login/",dict(username="alice_test",password="wrong"))
        self.assertEqual(response.status_code,429)
        self.assertEqual(self.client.post("/accounts/login/",dict(username="alice_test",password="A-Strong-Password-2026!")).status_code,429)
        call_command("axes_reset",verbosity=0)
        self.assertEqual(self.client.post("/accounts/login/",dict(username="alice_test",password="A-Strong-Password-2026!")).status_code,302)
