import hashlib

from django.conf import settings
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm
from django.contrib.auth.views import LoginView, LogoutView, PasswordChangeView
from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.http import Http404, HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from .forms import AccountCreationForm


def require_accounts():
    if not settings.VESNA_ACCOUNTS_ENABLED:
        raise Http404


def too_many_attempts(bucket, identifier, limit):
    key = hashlib.sha256(identifier.encode()).hexdigest()
    key = f"vesna-auth:{bucket}:{key}"
    if cache.add(key, 1, timeout=300):
        return False
    try:
        return cache.incr(key) > limit
    except ValueError:
        cache.add(key, 1, timeout=300)
        return False


def slow_down():
    response = HttpResponse("Urinishlar ko‘p. Besh daqiqadan keyin qayta urinib ko‘r.", status=429)
    response.headers["Retry-After"] = "300"
    return response


@method_decorator(never_cache, name="dispatch")
class AccountsEnabled:
    def dispatch(self, request, *args, **kwargs):
        require_accounts()
        return super().dispatch(request, *args, **kwargs)


class AccountLogin(AccountsEnabled, LoginView):
    template_name = "accounts/form.html"
    authentication_form = AuthenticationForm
    extra_context = {"heading": "Hisobga kirish", "action": "Kirish", "show_signup": True}
    next_page = reverse_lazy("accounts:home")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)
        form.fields["username"].label = "Taxallus"
        return form

    def post(self, request, *args, **kwargs):
        username = request.POST.get("username", "").strip().lower()
        if too_many_attempts("login-address", request.META.get("REMOTE_ADDR", ""), 90):
            return slow_down()
        if username and too_many_attempts("login-name", username, 12):
            return slow_down()
        return super().post(request, *args, **kwargs)


class AccountLogout(AccountsEnabled, LogoutView):
    next_page = reverse_lazy("accounts:login")


class AccountPasswordChange(AccountsEnabled, PasswordChangeView):
    template_name = "accounts/form.html"
    form_class = PasswordChangeForm
    extra_context = {"heading": "Parolni almashtirish", "action": "Saqlash"}
    success_url = reverse_lazy("accounts:home")


@never_cache
@require_http_methods(["GET", "POST"])
def signup(request):
    require_accounts()
    if request.user.is_authenticated:
        return redirect("accounts:home")
    if request.method == "POST" and too_many_attempts("signup", request.META.get("REMOTE_ADDR", ""), 24):
        return slow_down()
    form = AccountCreationForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        try:
            with transaction.atomic():
                user = form.save()
        except IntegrityError:
            if not form._meta.model.objects.filter(username=form.cleaned_data["username"]).exists():
                raise
            form.add_error("username", "Bu taxallus band. Boshqasini tanla.")
        else:
            login(request, user)
            return redirect("accounts:home")
    return render(request, "accounts/form.html", {
        "form": form, "heading": "Hisob ochish", "action": "Hisob ochish", "show_login": True,
        "note": "Taxallus tanla. Isming, telefon raqaming yoki elektron pochtangni yozishing shart emas.",
    })


@never_cache
@require_safe
@login_required(login_url="accounts:login")
def home(request):
    require_accounts()
    return render(request, "accounts/home.html")
