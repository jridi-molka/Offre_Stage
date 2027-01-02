import shutil
import tempfile
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.urls import reverse
from django.utils import timezone

from accounts.models import User
from offers.models import Company, Offer
from .models import Application

MEDIA_TEST = tempfile.mkdtemp()  # pour ne pas toucher au vrai dossier media


def pdf():
    return SimpleUploadedFile('cv.pdf', b'%PDF-1.4 test')


@override_settings(MEDIA_ROOT=MEDIA_TEST)
class ApplicationTests(TestCase):
    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_TEST, ignore_errors=True)

    def setUp(self):
        self.student = self.user('etudiant', 'student')
        self.other_student = self.user('autre_etudiant', 'student')
        self.owner = self.user('entreprise', 'company')
        self.other_owner = self.user('autre_entreprise', 'company')
        company = Company.objects.create(user=self.owner, name='A', city='Tunis')
        Company.objects.create(user=self.other_owner, name='B', city='Sfax')
        self.offer = Offer.objects.create(
            company=company, title='Stage', description='Test', city='Tunis',
            deadline=timezone.localdate() + timedelta(days=30), status='PB')
        self.apply_url = reverse('applications:apply', args=[self.offer.pk])

    def user(self, name, role):
        return User.objects.create_user(
            username=name, email=f'{name}@example.com', password='x', role=role)

    def application(self):
        return Application.objects.create(student=self.student, offer=self.offer, cv=pdf())

    def test_une_seule_candidature(self):
        self.client.force_login(self.student)
        self.client.post(self.apply_url, {'cv': pdf()})
        self.client.post(self.apply_url, {'cv': pdf()})
        self.assertEqual(Application.objects.count(), 1)

    def test_entreprise_ne_postule_pas(self):
        self.client.force_login(self.owner)
        response = self.client.post(self.apply_url, {'cv': pdf()})
        self.assertEqual(response.status_code, 403)
        self.assertEqual(Application.objects.count(), 0)

    def test_cv_non_pdf_refuse(self):
        self.client.force_login(self.student)
        # mauvaise extension, puis texte renommé en .pdf
        for name in ('cv.docx', 'cv.pdf'):
            fichier = SimpleUploadedFile(name, b'simple texte')
            response = self.client.post(self.apply_url, {'cv': fichier})
            self.assertIn('cv', response.context['form'].errors)
        self.assertEqual(Application.objects.count(), 0)

    def test_autre_etudiant_ne_telecharge_pas(self):
        application = self.application()
        self.client.force_login(self.other_student)
        response = self.client.get(
            reverse('applications:download_cv', args=[application.pk]))
        self.assertEqual(response.status_code, 403)

    def test_statut_seulement_par_le_proprietaire(self):
        application = self.application()
        url = reverse('applications:update_status', args=[application.pk])

        self.client.force_login(self.other_owner)
        self.assertEqual(self.client.post(url, {'status': 'IN'}).status_code, 404)
        application.refresh_from_db()
        self.assertEqual(application.status, 'PE')

        self.client.force_login(self.owner)
        self.client.post(url, {'status': 'IN'})
        application.refresh_from_db()
        self.assertEqual(application.status, 'IN')