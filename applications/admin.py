from django.contrib import admin
from .models import Application


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ('student', 'offer', 'status', 'created')
    list_filter = ('status',)
    search_fields = ('student__username', 'offer__title')