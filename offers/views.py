from django.db.models import Q
from django.views.generic import DetailView, ListView

from .models import Offer, Skill


def public_offers():
    return Offer.open_offers.select_related("company").prefetch_related("skills")


class OfferListView(ListView):
    template_name = "offers/offer_list.html"
    context_object_name = "offers"
    paginate_by = 6

    def get_queryset(self):
        params = self.request.GET
        offers = public_offers()
        query = params.get("q", "").strip()
        if query:
            offers = offers.filter(
                Q(title__icontains=query)
                | Q(description__icontains=query)
                | Q(company__name__icontains=query)
            )
        if params.get("city"):
            offers = offers.filter(city=params["city"])
        if params.get("type"):
            offers = offers.filter(type=params["type"])
        skill = params.get("skill")
        if skill:
            if not skill.isdecimal() or len(skill) > 19 or int(skill) >= 2**63:
                return offers.none()
            offers = offers.filter(skills__pk=skill).distinct()
        return offers.order_by("-created", "-pk")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["cities"] = (
            Offer.open_offers.order_by("city").values_list("city", flat=True).distinct()
        )
        context["types"] = Offer.Type.choices
        context["skills"] = Skill.objects.all()
        return context


class OfferDetailView(DetailView):
    template_name = "offers/offer_detail.html"
    context_object_name = "offer"
    query_pk_and_slug = True

    def get_queryset(self):
        return public_offers()
