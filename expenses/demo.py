"""Give anonymous visitors a read-only preview without signing them in."""
from django.conf import settings
from django.http import HttpResponseForbidden, Http404
from django.shortcuts import redirect
from django.utils.deprecation import MiddlewareMixin
from django.views.decorators.http import require_POST

from .models import User

READS = {"home", "Transactions", "get_transaction", "Charts", "favicon"}


def sample_user():
    key = str(settings.DEMO_USER_ID)
    if not key.isdecimal():
        return None
    return User.objects.filter(
        pk=int(key), username="FinSightDemo", is_active=True,
        is_staff=False, is_superuser=False, email="",
    ).first()


@require_POST
def start(request):
    if request.user.is_authenticated:
        return redirect("home")
    user = sample_user()
    if user is None:
        raise Http404
    request.session.flush()
    request.session["preview_id"] = user.pk
    return redirect("home")


@require_POST
def leave(request):
    if request.session.get("preview_id") or request.is_demo:
        request.session.flush()
    return redirect("account_login")


class DemoAccess(MiddlewareMixin):
    def process_view(self, request, view_func, view_args, view_kwargs):
        name = request.resolver_match.view_name
        preview = request.session.get("preview_id")
        request.is_demo = False
        if request.user.is_authenticated:
            if str(request.user.pk) != str(settings.DEMO_USER_ID):
                return None
            # Also restrict direct sign-in by the dedicated account.
            if name == "account_logout":
                return None
        elif not preview:
            if name in {"home", "account_login"}:
                request.demo_available = sample_user() is not None
            return None

        request.is_demo = True
        if name == "demo_exit":
            return None
        if name not in READS or request.method not in {"GET", "HEAD"}:
            return HttpResponseForbidden("Read-only demo. Exit the demo to use your own account.")
        user = sample_user()
        if not user or (preview and user.pk != preview):
            request.session.flush()
            return redirect("account_login")
        # Request only. Never install authentication credentials in the session.
        request.user = user
        return None
