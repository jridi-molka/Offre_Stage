from datetime import timedelta
from io import StringIO

from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from applications.models import Application

from .models import Company, Offer, Skill


class PublicOfferTests(TestCase):

    @classmethod
    def setUpTestData(cls):
        user = get_user_model().objects.create_user(
            username="demo",
            email="demo@example.com",
            role="company"
        )

        cls.company = Company.objects.create(
            user=user,
            name="Studio",
            city="Tunis"
        )

        cls.skill = Skill.objects.create(name="Python")

    def make_offer(self, title, status=Offer.Status.PUBLISHED, days=0):
        offer = Offer.objects.create(
            company=self.company,
            title=title,
            description="Analyse de ventes",
            city="Tunis",
            deadline=timezone.localdate() + timedelta(days=days),
            status=status,
        )

        offer.skills.add(self.skill)
        return offer

    def test_home_redirect(self):
        response = self.client.get("/")

        self.assertRedirects(
            response,
            reverse("offers:offer_list")
        )

        response = self.client.get("/", {"q": "Django"})

        self.assertRedirects(
            response,
            reverse("offers:offer_list") + "?q=Django"
        )

    def test_visibility_and_direct_access(self):
        visible = self.make_offer("Stage Django")

        hidden = [
            self.make_offer("Brouillon privé", Offer.Status.DRAFT),
            self.make_offer("Stage expiré", days=-1),
            self.make_offer("Stage fermé", Offer.Status.CLOSED),
        ]

        response = self.client.get(reverse("offers:offer_list"))

        self.assertContains(response, visible.title)

        for offer in hidden:
            self.assertNotContains(response, offer.title)

        self.assertContains(
            self.client.get(visible.get_absolute_url()),
            "Analyse de ventes"
        )

        for offer in hidden:
            self.assertEqual(
                self.client.get(offer.get_absolute_url()).status_code,
                404
            )

    def test_search_and_filters(self):
        url = reverse("offers:offer_list")
        offer = self.make_offer("Stage web")

        for query in ["WEB", "ventes", "studio"]:
            self.assertContains(
                self.client.get(url, {"q": query}),
                offer.title
            )

        for key, value in [
            ("q", "mobile"),
            ("city", "Sfax"),
            ("type", "SU"),
            ("skill", "invalide"),
            ("skill", self.skill.pk + 1),
        ]:
            self.assertNotContains(
                self.client.get(url, {key: value}),
                offer.title
            )

    def test_pagination_preserves_filters(self):
        for number in range(7):
            self.make_offer(f"Stage {number}")

        params = {
            "q": "Stage",
            "city": "Tunis",
            "type": "PF",
            "skill": self.skill.pk
        }

        url = reverse("offers:offer_list")

        first = self.client.get(url, params)

        self.assertEqual(len(first.context["offers"]), 6)

        self.assertContains(
            first,
            f"?page=2&q=Stage&city=Tunis&type=PF&skill={self.skill.pk}"
        )

        second = self.client.get(url, {**params, "page": 2})

        self.assertEqual(len(second.context["offers"]), 1)

        self.assertNotIn(
            second.context["offers"][0],
            first.context["offers"]
        )


class CompanyTests(TestCase):

    def setUp(self):
        self.user = get_user_model().objects.create_user(
            username="owner",
            email="owner@example.com",
            role="company"
        )

        self.client.force_login(self.user)

        self.dashboard = reverse("offers:company_dashboard")
        self.profile = reverse("offers:company_profile")
        self.create = reverse("offers:offer_create")

        self.data = dict(
            title="Stage web",
            city="Tunis",
            description="Django",
            deadline=timezone.localdate(),
            duration_months=4,
            type="PF",
            status="DF"
        )

    def test_profile_required_and_editable(self):
        self.assertRedirects(
            self.client.get(self.create),
            self.profile
        )

        self.assertRedirects(
            self.client.get(self.dashboard),
            self.profile
        )

        for name in ["Studio", "Studio Plus"]:
            response = self.client.post(
                self.profile,
                {"name": name, "city": "Tunis"}
            )

            self.assertRedirects(response, self.dashboard)

            self.assertEqual(
                Company.objects.get(user=self.user).name,
                name
            )

    def test_crud_and_deadline(self):
        company = Company.objects.create(
            user=self.user,
            name="Studio",
            city="Tunis"
        )

        self.assertEqual(
            self.client.get(self.create).status_code,
            200
        )

        invalid = dict(
            self.data,
            deadline=timezone.localdate() - timedelta(days=1)
        )

        self.assertContains(
            self.client.post(self.create, invalid),
            "déjà passée"
        )

        self.assertFalse(Offer.objects.exists())

        self.assertRedirects(
            self.client.post(self.create, self.data),
            self.dashboard
        )

        offer = Offer.objects.get(company=company)

        self.assertContains(
            self.client.get(self.dashboard),
            offer.title
        )

        edit = reverse("offers:offer_update", args=[offer.pk])
        delete = reverse("offers:offer_delete", args=[offer.pk])

        self.assertContains(
            self.client.get(edit),
            offer.title
        )

        self.assertRedirects(
            self.client.post(
                edit,
                dict(self.data, title="Stage IA")
            ),
            self.dashboard
        )

        self.assertContains(
            self.client.get(delete),
            "Stage IA"
        )

        self.assertRedirects(
            self.client.post(delete),
            self.dashboard
        )

        self.assertFalse(Offer.objects.exists())

    def test_other_company_cannot_manage_offer(self):
        other = get_user_model().objects.create_user(
            username="other",
            email="other@example.com",
            role="company"
        )

        foreign = Company.objects.create(
            user=other,
            name="B",
            city="Sfax"
        )

        own = Company.objects.create(
            user=self.user,
            name="A",
            city="Tunis"
        )

        offer = Offer.objects.create(
            company=foreign,
            **self.data
        )

        self.assertNotContains(
            self.client.get(self.dashboard),
            offer.title
        )

        for action in ["offer_update", "offer_delete"]:
            url = reverse(
                "offers:" + action,
                args=[offer.pk]
            )

            self.assertEqual(
                self.client.get(url).status_code,
                404
            )

            self.assertEqual(
                self.client.post(url, self.data).status_code,
                404
            )

        self.client.post(
            self.create,
            dict(self.data, company=foreign.pk)
        )

        self.assertEqual(
            Offer.objects.get(company=own).title,
            self.data["title"]
        )

        self.assertTrue(
            Offer.objects.filter(
                pk=offer.pk,
                company=foreign
            ).exists()
        )

    def test_student_and_guest(self):
        self.user.role = "student"
        self.user.save()

        self.assertEqual(
            self.client.post(self.create, self.data).status_code,
            403
        )

        self.assertEqual(
            self.client.get(self.profile).status_code,
            403
        )

        self.client.logout()

        self.assertRedirects(
            self.client.get(self.create),
            reverse("accounts:login") + "?next=" + self.create
        )


class DashboardTests(TestCase):

    def setUp(self):
        call_command("seed_demo", stdout=StringIO())

        self.owner = get_user_model().objects.get(
            username="demo_atlas"
        )

    def test_seed_twice(self):
        call_command("seed_demo", stdout=StringIO())

        self.assertEqual(
            get_user_model().objects.filter(role="student").count(),
            3
        )

        self.assertEqual(Company.objects.count(), 2)
        self.assertEqual(Skill.objects.count(), 6)
        self.assertEqual(Offer.objects.count(), 10)
        self.assertEqual(Offer.open_offers.count(), 7)

        self.assertFalse(
            self.owner.has_usable_password()
        )

    def test_latest_offers(self):
        response = self.client.get(reverse("accounts:login"))

        latest = list(
            Offer.open_offers.order_by("-created", "-pk")
        )

        self.assertContains(
            response,
            "Dernières offres ouvertes"
        )

        for offer in latest[:3]:
            self.assertContains(response, offer.title)

        self.assertNotContains(response, latest[3].title)

        for hidden in Offer.objects.exclude(
            pk__in=Offer.open_offers.values("pk")
        ):
            self.assertNotContains(response, hidden.title)

    def test_dashboard_counts_by_offer(self):
        offer = self.owner.company.offers.first()

        students = get_user_model().objects.filter(
            role="student"
        )

        for student in students:
            Application.objects.create(
                student=student,
                offer=offer,
                cv="test.pdf"
            )

        self.client.force_login(self.owner)

        url = reverse("offers:company_dashboard")
        response = self.client.get(url)

        self.assertContains(
            response,
            "En attente <strong>3</strong>"
        )

        Application.objects.filter(
            student=students.first()
        ).update(
            status=Application.Status.INTERVIEW
        )

        response = self.client.get(url)

        counts = {
            row.pk: (
                row.total_applications,
                row.pending_applications
            )
            for row in response.context["offers"]
        }

        self.assertEqual(counts.pop(offer.pk), (3, 2))
        self.assertEqual(len(counts), 4)
        self.assertEqual(set(counts.values()), {(0, 0)})

        self.assertContains(
            response,
            "Candidatures reçues <strong>3</strong>"
        )

        self.assertContains(
            response,
            "En attente <strong>2</strong>"
        )
    def test_dashboard_pagination(self):
        company = self.owner.company

        for number in range(2):
            Offer.objects.create(
                company=company,
                title=f"Stage test {number}",
                description="Test de pagination",
                city=company.city,
                deadline=timezone.localdate(),
            )

        self.client.force_login(self.owner)

        url = reverse("offers:company_dashboard")

        first = self.client.get(url)

        second = self.client.get(url, {"page": 2})

        self.assertContains(first, 'href="?page=2"')

        self.assertContains(second, 'href="?page=1"')

        self.assertEqual(
            first.context["paginator"].num_pages,
            2
        )

        self.assertEqual(
            len(first.context["offers"]),
            6
        )

        self.assertEqual(
            len(second.context["offers"]),
            1
        )

        expected = list(
            company.offers.order_by("-created", "-pk")
        )

        displayed = (
            list(first.context["offers"])
            + list(second.context["offers"])
        )

        self.assertEqual(displayed, expected)