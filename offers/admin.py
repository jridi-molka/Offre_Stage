from django.contrib import admin

from .models import Company, Offer, Skill


@admin.register(Company)
class CompanyAdmin(admin.ModelAdmin):
    list_display = ("name", "city", "user")
    list_filter = ("city",)
    search_fields = ("name", "city", "user__username")


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ("name",)
    search_fields = ("name",)
    list_filter = ("name",)


@admin.register(Offer)
class OfferAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "city", "type", "status", "deadline")
    list_filter = ("status", "type", "city", "skills")
    search_fields = ("title", "description", "company__name")
    filter_horizontal = ("skills",)
    readonly_fields = ("slug",)
