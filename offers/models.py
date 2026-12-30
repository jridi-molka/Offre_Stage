from django.conf import settings
from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.utils.text import slugify


class Company(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                                related_name='company')
    name = models.CharField(max_length=150)
    city = models.CharField(max_length=100)
    website = models.URLField(blank=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'companies'

    def __str__(self):
        return self.name


class Skill(models.Model):
    name = models.CharField(max_length=50, unique=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class OpenOfferManager(models.Manager):
    """Offres publiées dont la date limite n'est pas dépassée."""

    def get_queryset(self):
        return super().get_queryset().filter(
            status=Offer.Status.PUBLISHED, deadline__gte=timezone.localdate())


class Offer(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'DF', 'Brouillon'
        PUBLISHED = 'PB', 'Publiée'
        CLOSED = 'CL', 'Clôturée'

    class Type(models.TextChoices):
        SUMMER = 'SU', "Stage d'été"
        PFE = 'PF', 'PFE'
        PART_TIME = 'PT', 'Alternance'

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='offers')
    skills = models.ManyToManyField(Skill, related_name='offers', blank=True)
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, blank=True)
    description = models.TextField()
    city = models.CharField(max_length=100)
    type = models.CharField(max_length=2, choices=Type.choices, default=Type.PFE)
    duration_months = models.PositiveIntegerField(default=4)
    deadline = models.DateField()
    status = models.CharField(max_length=2, choices=Status.choices, default=Status.DRAFT)
    created = models.DateTimeField(auto_now_add=True)
    updated = models.DateTimeField(auto_now=True)

    objects = models.Manager()
    open_offers = OpenOfferManager()

    class Meta:
        ordering = ['-created']
        indexes = [models.Index(fields=['-created'])]
        constraints = [
            models.CheckConstraint(check=models.Q(duration_months__gte=1),
                                   name='duration_at_least_one_month'),
        ]

    def __str__(self):
        return self.title

    def save(self, *args, **kwargs):
        self.slug = slugify(self.title) or 'offre'
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('offers:offer_detail', args=[self.pk, self.slug])

    @property
    def is_open(self):
        return (self.status == self.Status.PUBLISHED
                and self.deadline >= timezone.localdate())