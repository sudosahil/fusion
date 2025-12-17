from rest_framework import permissions

class IsSPVOrAdmin(permissions.BasePermission):
    """
    Allocates permissions to SPV Officials and Superusers.
    """
    def has_permission(self, request, view):
        if not request.user.is_authenticated:
            return False
        return request.user.role in ['SPV_Official', 'PMNC_Team'] or request.user.is_superuser

class IsAssistantEngineer(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'Assistant_Engineer'

class IsContractor(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'EPC_Contractor'

class IsPMNC(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.role == 'PMNC_Team'
