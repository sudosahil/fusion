from rest_framework import viewsets, permissions
from .models import Contract
from .serializers import ContractSerializer
from users.permissions import IsSPVOrAdmin

class ContractViewSet(viewsets.ModelViewSet):
    queryset = Contract.objects.all().order_by('-created_at')
    serializer_class = ContractSerializer
    filterset_fields = ['project', 'status']
    
    def get_permissions(self):
        # Only SPV/Admin can manage contracts
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            return [IsSPVOrAdmin()]
        return [permissions.IsAuthenticated()]
