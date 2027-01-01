from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from offers.models import Company, Offer, Skill

User = get_user_model()
SKILLS = ("Python", "Django", "SQL", "Java", "React", "Angular")
# Titre, compétences, délai en jours, statut
OFFERS = [
    ("Portail des associations", ("Python", "Django"), 60, Offer.Status.PUBLISHED),
    ("Suivi des livraisons", ("Java", "SQL"), 45, Offer.Status.PUBLISHED),
    ("Analyse des ventes", ("Python", "SQL"), 30, Offer.Status.PUBLISHED),
    ("Calendrier partagé", ("Angular", "Java"), 50, Offer.Status.PUBLISHED),
    ("Interface de réservation", ("React", "Django"), 25, Offer.Status.PUBLISHED),
    ("Catalogue de produits", ("React", "Java"), 40, Offer.Status.PUBLISHED),
    ("Visualisation des stocks", ("Angular", "SQL"), 20, Offer.Status.PUBLISHED),
    ("Gestion des congés", ("Python", "Django"), 35, Offer.Status.DRAFT),
    ("Suivi des commandes", ("Java", "SQL"), 15, Offer.Status.CLOSED),
    ("Tableau de bord énergie", ("React", "Python"), -5, Offer.Status.PUBLISHED),
]


def demo_user(username, role):
    email = f"{username}@example.com"
    user = User.objects.filter(username=username).first()
    if user is None:
        return User.objects.create_user(username=username, email=email, role=role)
    if user.email != email or user.role != role or user.is_staff or user.is_superuser:
        raise CommandError(f"Compte existant incompatible : {username}")
    return user


class Command(BaseCommand):
    help = "Ajoute un jeu de démonstration sans modifier les fiches existantes."

    @transaction.atomic
    def handle(self, *args, **options):
        companies = []
        for username, name, city in [
            ("demo_atlas", "Atlas Studio", "Tunis"),
            ("demo_dune", "Dune Logic", "Sfax"),
        ]:
            company, _ = Company.objects.get_or_create(
                user=demo_user(username, User.Role.COMPANY),
                defaults={"name": name, "city": city},
            )
            companies.append(company)

        for number in range(1, 4):
            demo_user(f"demo_student_{number}", User.Role.STUDENT)
        skills = {name: Skill.objects.get_or_create(name=name)[0] for name in SKILLS}
        created_count = 0
        for index, (title, names, days, status) in enumerate(OFFERS):
            company = companies[index % 2]
            offer, created = Offer.objects.get_or_create(
                company=company, title=title,
                defaults={
                    "city": company.city,
                    "description": f"Concevoir et tester le projet « {title} » avec "
                                   + " et ".join(names) + ".",
                    "deadline": timezone.localdate() + timedelta(days=days),
                    "status": status,
                    "type": Offer.Type.SUMMER if index % 3 == 0 else Offer.Type.PFE,
                    "duration_months": 2 if index % 3 == 0 else 6,
                },
            )
            if created:
                offer.skills.set(skills[name] for name in names)
                created_count += 1
        self.stdout.write(self.style.SUCCESS(f"Offres ajoutées : {created_count}"))
        self.stdout.write("Pour activer un compte : python manage.py changepassword demo_atlas")
