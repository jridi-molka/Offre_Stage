from datetime import timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from .models import Company, Offer, Skill


class PublicOfferTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        user = get_user_model().objects.create_user(
            username="demo", email="demo@example.com", role="company"
        )
        cls.company = Company.objects.create(user=user, name="Studio", city="Tunis")
        cls.skill = Skill.objects.create(name="Python")

    def make_offer(self, title, status=Offer.Status.PUBLISHED, days=0):
        offer = Offer.objects.create(
            company=self.company, title=title, description="Analyse de ventes",
            city="Tunis", deadline=timezone.localdate() + timedelta(days=days),
            status=status,
        )
        offer.skills.add(self.skill)
        return offer

    def test_visibility_and_direct_access(self):
        visible = self.make_offer("Stage Django")
        hidden = [
            self.make_offer("Brouillon privé", Offer.Status.DRAFT),
            self.make_offer("Stage expiré", days=-1),
            self.make_offer("Stage fermé", Offer.Status.CLOSED),
        ]
        for url in ["/", reverse("offers:offer_list")]:
            response = self.client.get(url)
            self.assertContains(response, visible.title)
            for offer in hidden:
                self.assertNotContains(response, offer.title)
        self.assertContains(self.client.get(visible.get_absolute_url()), "Analyse de ventes")
        for offer in hidden:
            self.assertEqual(self.client.get(offer.get_absolute_url()).status_code, 404)

    def test_search_and_filters(self):
        offer = self.make_offer("Stage web")
        for query in ["WEB", "ventes", "studio"]:
            self.assertContains(self.client.get("/", {"q": query}), offer.title)
        for key, value in [
            ("q", "mobile"), ("city", "Sfax"), ("type", "SU"),
            ("skill", "invalide"), ("skill", self.skill.pk + 1),
        ]:
            self.assertNotContains(self.client.get("/", {key: value}), offer.title)

    def test_pagination_preserves_filters(self):
        for number in range(7):
            self.make_offer(f"Stage {number}")
        params = {"q": "Stage", "city": "Tunis", "type": "PF", "skill": self.skill.pk}
        first = self.client.get("/", params)
        self.assertEqual(len(first.context["offers"]), 6)
        self.assertContains(
            first, f"?page=2&q=Stage&city=Tunis&type=PF&skill={self.skill.pk}"
        )
        second = self.client.get("/", {**params, "page": 2})
        self.assertEqual(len(second.context["offers"]), 1)
        self.assertNotIn(second.context["offers"][0], first.context["offers"])
