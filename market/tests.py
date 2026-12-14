from io import BytesIO, StringIO
from tempfile import TemporaryDirectory
from PIL import Image
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from django.core.management import call_command
from django.test import TestCase, Client
from .models import Listing, Species, Preference, Saved, Inquiry
from .services import PriceIndex


class MarketTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed", stdout=StringIO())
        cls.buyer = User.objects.create_user("buyer")
        cls.owner = User.objects.create_user("owner")
        cls.species = Species.objects.get(pk=1)

    def setUp(self):
        self.payload = dict(
            title="Моя монстера",
            city="Омск",
            species=self.species.pk,
            stage="Укоренено",
            delivery="both",
            price=850,
            description="Два листа",
        )
        self.prefs = dict(light=2, water=2, level=2, budget=30000)
        self.client.force_login(self.owner)

    def publish(self):
        response = self.client.post("/new/", self.payload)
        self.assertEqual(response.status_code, 302)
        return Listing.objects.get(seller=self.owner)

    def test_seed(self):
        call_command("seed", stdout=StringIO())
        self.assertEqual(Listing.objects.count(), 60)
        self.assertEqual(Species.objects.count(), 12)

    def test_match(self):
        result = self.client.post("/match/", self.prefs)
        self.assertEqual(result.context["items"][0].score, 100)
        self.assertTrue(Preference.objects.filter(user=self.owner).exists())
        self.prefs.update(pets="on", budget=2000)
        rows = self.client.post("/match/", self.prefs).context["items"]
        self.assertTrue(rows)
        self.assertTrue(all(x.species.pet_ok and x.price <= 2000 for x in rows))
        self.assertEqual(Preference.objects.count(), 1)

    def test_empty(self):
        self.prefs["budget"] = 1
        self.assertContains(
            self.client.post("/match/", self.prefs), "Ничего не найдено"
        )

    def test_price(self):
        item = Listing.objects.get(source="prototype-0-0")
        peers = Listing.objects.filter(species=item.species).exclude(pk=item.pk)
        for row, value in zip(peers.order_by("pk"), [10, 20, 30, 40]):
            row.price = value
            row.save()
        self.assertEqual(PriceIndex().annotate(item).analysis["median"], 25)
        peers.update(active=False)
        self.assertIsNone(PriceIndex().annotate(item).analysis)

    def test_catalog(self):
        rows = self.client.get(
            "/", {"q": "МОНСТЕРА", "city": "москва", "order": "deal"}
        ).context["items"]
        self.assertTrue(rows)
        self.assertTrue(all(x.analysis["discount"] > 0 for x in rows))
        self.assertEqual(self.client.get("/?page=2").status_code, 200)

    def test_invalid(self):
        self.payload["price"] = -1
        result = self.client.post("/new/", self.payload)
        self.assertIn("price", result.context["form"].errors)
        self.assertFalse(Listing.objects.filter(seller=self.owner).exists())

    def test_permissions(self):
        p = self.publish()
        self.client.force_login(self.buyer)
        for action in ("edit", "archive"):
            self.assertEqual(
                self.client.post(f"/{action}/{p.pk}/", self.payload).status_code, 404
            )
        self.client.force_login(self.owner)
        self.payload["price"] = 925
        self.client.post(f"/edit/{p.pk}/", self.payload)
        p.refresh_from_db()
        self.assertEqual(p.price, 925)
        self.client.post(f"/archive/{p.pk}/")
        self.assertEqual(self.client.get(f"/plant/{p.pk}/").status_code, 404)

    def test_lists(self):
        p = self.publish()
        self.client.force_login(self.buyer)
        for kind in ["fav", "cart"]:
            self.client.post(f"/save/{p.pk}/{kind}/")
        self.assertEqual(self.client.get("/account/").context["total"], 850)
        self.client.post(f"/save/{p.pk}/cart/")
        self.assertEqual(Saved.objects.count(), 1)
        self.client.force_login(self.owner)
        self.client.post(f"/save/{p.pk}/cart/")
        self.assertFalse(self.client.get("/account/").context["favorites"])
        self.client.force_login(self.buyer)
        self.assertEqual(self.client.get("/account/").context["total"], 0)

    def test_inquiry(self):
        p = self.publish()
        self.client.force_login(self.buyer)
        for _ in range(2):
            self.client.post(f"/plant/{p.pk}/", {"message": "Можно забрать?"})
        inquiry = Inquiry.objects.get()
        url = f"/reply/{inquiry.pk}/"
        self.assertEqual(self.client.post(url, {"reply": "Нет"}).status_code, 404)
        self.client.force_login(self.owner)
        self.client.post(url, {"reply": "Завтра утром"})
        self.client.force_login(self.buyer)
        self.assertContains(self.client.get("/account/"), "Завтра утром")

    def test_photo(self):
        with TemporaryDirectory() as folder, self.settings(MEDIA_ROOT=folder):
            pic = BytesIO()
            Image.new("RGB", (16, 16)).save(pic, "PNG")
            self.payload["photo"] = SimpleUploadedFile(
                "leaf.png", pic.getvalue(), content_type="image/png"
            )
            p = self.publish()
            self.assertTrue(p.photo.name.endswith(".jpg"))
            self.assertContains(self.client.get(f"/plant/{p.pk}/"), p.photo.url)

    def test_csrf(self):
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.owner)
        self.assertEqual(client.post("/new/", self.payload).status_code, 403)
        self.assertEqual(self.client.get("/save/1/cart/").status_code, 405)

    def test_auth(self):
        self.client.logout()
        self.assertEqual(self.client.get("/new/").status_code, 302)
        import secrets

        password = secrets.token_urlsafe(24)
        self.client.post(
            "/signup/", dict(username="garden", password1=password, password2=password)
        )
        self.assertContains(self.client.get("/account/"), "garden")
        self.client.post("/logout/")
        self.assertEqual(
            self.client.post(
                "/login/", dict(username="garden", password=password)
            ).status_code,
            302,
        )

