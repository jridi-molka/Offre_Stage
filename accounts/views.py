from django.contrib import messages
from django.contrib.auth import login, logout
from django.shortcuts import redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .forms import LoginForm, SignupForm


def redirect_by_role(user):
    if user.role == 'company':
        if hasattr(user, 'company'):
            return redirect('offers:company_dashboard')
        return redirect('offers:company_profile')
    return redirect('offers:offer_list')


def signup(request):
    if request.user.is_authenticated:
        return redirect_by_role(request.user)
    form = SignupForm(request.POST or None)
    if request.method == 'POST':
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'Bienvenue {user.username} ! Votre compte est prêt.')
            return redirect_by_role(user)
        messages.error(request, 'Presque ! Corrigez les points signalés ci-dessous.')
    return render(request, 'accounts/signup.html', {'form': form})


def login_view(request):
    form = LoginForm(request, data=request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.get_user()
        login(request, user)
        messages.success(request, f'Content de vous revoir, {user.username} !')
        next_url = request.GET.get('next')
        if next_url and url_has_allowed_host_and_scheme(
                next_url, allowed_hosts={request.get_host()},
                require_https=request.is_secure()):
            return redirect(next_url)
        return redirect_by_role(user)
    return render(request, 'accounts/login.html', {'form': form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, 'Vous êtes déconnecté. À bientôt !')
    return redirect('accounts:login')