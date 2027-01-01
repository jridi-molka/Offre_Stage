from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views.decorators.http import require_http_methods
from django.views.generic import CreateView, DeleteView, DetailView, ListView, UpdateView

from accounts.mixins import CompanyRequiredMixin

from applications.models import Application

from .forms import CompanyForm, OfferForm
from .models import Company, Offer, Skill
from applications.models import Application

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
        # ajouté : les offres où l'étudiant a déjà postulé
        user = self.request.user
        if user.is_authenticated and user.role == "student":
            context["applied_ids"] = set(
                Application.objects.filter(student=user).values_list("offer_id", flat=True)
            )
        return context
    


class OfferDetailView(DetailView):
    template_name = "offers/offer_detail.html"
    context_object_name = "offer"
    query_pk_and_slug = True

    def get_queryset(self):
        return public_offers()

@login_required
@require_http_methods(["GET", "POST"])
def company_profile(request):

    if request.user.role != "company":
        raise PermissionDenied

    company = Company.objects.filter(
        user=request.user
    ).first()

    if request.method == "POST":
        form = CompanyForm(
            request.POST,
            instance=company
        )

        if form.is_valid():
            company = form.save(commit=False)
            company.user = request.user
            company.save()

            messages.success(request, "Profil enregistré.")

            return redirect("offers:company_dashboard")

    else:
        form = CompanyForm(instance=company)

    return render(
        request,
        "offers/company_profile.html",
        {"form": form}
    )


class CompanyOffersMixin(CompanyRequiredMixin):
    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated and request.user.role == "company":
            if not hasattr(request.user, "company"):
                messages.info(request, "Complétez votre profil pour gérer vos offres.")
                return redirect("offers:company_profile")
        return super().dispatch(request, *args, **kwargs)

    def get_queryset(self):
        return Offer.objects.filter(company=self.request.user.company)


class CompanyDashboardView(CompanyOffersMixin, ListView):
    template_name = "offers/company_dashboard.html"
    context_object_name = "offers"
    paginate_by = 6

    def get_queryset(self):
        return super().get_queryset().annotate(
            total_applications=Count("applications"),
            pending_applications=Count(
                "applications",
                filter=Q(
                    applications__status=Application.Status.PENDING
                )
            ),
        ).order_by("-created", "-pk")


class OfferEditorMixin(CompanyOffersMixin):
    form_class = OfferForm
    template_name = "offers/offer_form.html"
    success_url = reverse_lazy("offers:company_dashboard")

    def form_valid(self, form):
        form.instance.company = self.request.user.company
        response = super().form_valid(form)
        messages.success(self.request, "Offre enregistrée.")
        return response


class OfferCreateView(OfferEditorMixin, CreateView):
    pass


class OfferUpdateView(OfferEditorMixin, UpdateView):
    pass


class OfferDeleteView(CompanyOffersMixin, DeleteView):
    template_name = "offers/offer_confirm_delete.html"
    success_url = reverse_lazy("offers:company_dashboard")
    http_method_names = ["get", "post", "head", "options"]
