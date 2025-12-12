from rest_framework import permissions


class IsActiveEmployee(permissions.BasePermission):
    """Разрешает доступ только аутентифицированным активным пользователям"""

    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False

        return request.user.is_active
