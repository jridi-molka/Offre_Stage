from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError
from django.http import FileResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.generic import ListView

from accounts.mixins import StudentRequiredMixin
from offers.models import Offer
from .forms import ApplicationForm
from .models import Application

from django.views.decorators.http import require_POST
from accounts.mixins import CompanyRequiredMixin



@login_required
def apply(request, offer_id):
    if request.user.role != 'student':
        raise PermissionDenied
    offer = get_object_or_404(Offer.open_offers, pk=offer_id)
    if Application.objects.filter(student=request.user, offer=offer).exists():
        messages.info(request, 'Vous avez déjà postulé à cette offre.')
        return redirect('applications:my_applications')

    form = ApplicationForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        application = form.save(commit=False)
        application.student = request.user
        application.offer = offer
        try:
            application.save()
            messages.success(request, 'Candidature envoyée. Bonne chance !')
        except IntegrityError:  # double envoi du formulaire
            messages.info(request, 'Vous avez déjà postulé à cette offre.')
        return redirect('applications:my_applications')
    return render(request, 'applications/apply.html', {'form': form, 'offer': offer})


class MyApplicationsView(StudentRequiredMixin, ListView):
    template_name = 'applications/my_applications.html'
    context_object_name = 'applications'
    paginate_by = 10

    def get_queryset(self):
        return Application.objects.filter(
            student=self.request.user).select_related('offer__company')


@login_required
def download_cv(request, pk):
    application = get_object_or_404(Application, pk=pk)
    user = request.user
    if not (user == application.student
            or user == application.offer.company.user
            or user.is_superuser):
        raise PermissionDenied
    return FileResponse(application.cv.open('rb'), as_attachment=True,
                        filename=f'cv_{application.pk}.pdf')




class OfferApplicationsView(CompanyRequiredMixin, ListView):
    template_name = 'applications/offer_applications.html'
    context_object_name = 'applications'
    paginate_by = 10

    def get_queryset(self):
        # 404 si l'offre appartient à une autre entreprise
        self.offer = get_object_or_404(
            Offer, pk=self.kwargs['offer_id'], company__user=self.request.user)
        queryset = self.offer.applications.select_related('student')
        status = self.request.GET.get('status')
        if status in Application.Status.values:
            queryset = queryset.filter(status=status)
        return queryset

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['offer'] = self.offer
        context['statuses'] = Application.Status.choices
        return context


@login_required
@require_POST
def update_status(request, pk):
    application = get_object_or_404(
        Application, pk=pk, offer__company__user=request.user)
    status = request.POST.get('status')
    if status in Application.Status.values:
        application.status = status
        application.save()
        messages.success(request, 'Statut mis à jour.')
    else:
        messages.error(request, 'Ce statut n’existe pas.')
    return redirect('applications:offer_applications', offer_id=application.offer_id)