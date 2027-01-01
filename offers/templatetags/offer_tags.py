from django import template

from offers.models import Offer

register = template.Library()


@register.inclusion_tag("offers/latest_offers.html")
def latest_offers():
    offers = Offer.open_offers.select_related("company").order_by("-created", "-pk")
    return {"latest": offers[:3]}
