from functools import wraps

from django.core.exceptions import PermissionDenied

from .permissions import is_admin_or_seller


def seller_or_admin_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        if not is_admin_or_seller(request.user):
            raise PermissionDenied("Bu amal uchun admin yoki sotuvchi huquqi kerak.")
        return view_func(request, *args, **kwargs)

    return wrapped
