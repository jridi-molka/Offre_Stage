from django.db import models

# Create your models here.
from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.validators import FileExtensionValidator
from django.db import models


def validate_cv_size(file):
    if file.size > 2 * 1024 * 1024:
        raise ValidationError('Le CV ne doit pas dépasser 2 Mo.')
    # un vrai PDF commence toujours par %PDF-
    file.seek(0)
    debut = file.read(5)
    file.seek(0)
    if debut != b'%PDF-':
        raise ValidationError('Ce fichier n’est pas un vrai PDF.')

class Application(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PE', 'En attente'
        INTERVIEW = 'IN', 'Entretien'
        ACCEPTED = 'AC', 'Acceptée'
        REJECTED = 'RE', 'Refusée'

    student = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='applications')
    offer = models.ForeignKey('offers.Offer', on_delete=models.CASCADE,
                              related_name='applications')
    cv = models.FileField(upload_to='cvs/%Y/%m/',
                          validators=[FileExtensionValidator(['pdf']), validate_cv_size])
    message = models.TextField(blank=True)
    status = models.CharField(max_length=2, choices=Status.choices, default=Status.PENDING)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created']
        constraints = [
            models.UniqueConstraint(fields=['student', 'offer'],
                                    name='one_application_per_offer'),
        ]

    def __str__(self):
        return f'{self.student} -> {self.offer}'