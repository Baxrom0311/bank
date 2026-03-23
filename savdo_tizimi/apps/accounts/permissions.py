from rest_framework.permissions import SAFE_METHODS, BasePermission

from .models import CustomUser


def is_admin_or_seller(user):
    if not user or not user.is_authenticated:
        return False
    return user.is_superuser or getattr(user, 'role', None) in {
        CustomUser.Role.ADMIN,
        CustomUser.Role.SELLER,
    }


class IsAdminOrSellerOrReadOnly(BasePermission):
    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in SAFE_METHODS:
            return True
        return is_admin_or_seller(request.user)
