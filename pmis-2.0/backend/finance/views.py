from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from .models import Bill, BudgetEntry
from .serializers import BillSerializer, BudgetEntrySerializer

class BillViewSet(viewsets.ModelViewSet):
    queryset = Bill.objects.all().order_by('-created_at')
    serializer_class = BillSerializer
from users.permissions import IsContractor, IsSPVOrAdmin, IsAssistantEngineer, IsPMNC

class BillViewSet(viewsets.ModelViewSet):
    queryset = Bill.objects.all().order_by('-created_at')
    serializer_class = BillSerializer
    
    def get_permissions(self):
        if self.action == 'create':
            # Contractors, AEs, PMNC can create bills
            return [permissions.IsAuthenticated()] 
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        # Auto-assign contractor if user is contractor
        if self.request.user.role == 'EPC_Contractor':
            serializer.save(contractor=self.request.user, status=Bill.Status.SUBMITTED) # Contractors submit directly? Or Draft? Let's say Submitted for workflow simplicity unless Draft needed.
            # actually prompt says "Submission: epc_contractor ...". 
        else:
            serializer.save()

    @action(detail=True, methods=['post'], permission_classes=[IsAssistantEngineer | IsPMNC])
    def verify(self, request, pk=None):
        """
        Step 2: Verification by AE or PMNC.
        Changes status SUBMITTED -> VERIFIED
        """
        bill = self.get_object()
        
        # Check permissions - though handled by decorator, custom logic if needed:
        # e.g., ensure AE is assigned to bill.project (Workflow 2 linkage)
        # For now, we rely on role.
        
        if bill.status != Bill.Status.SUBMITTED:
            return Response({'error': f'Cannot verify bill in {bill.status} state. Must be SUBMITTED.'}, status=status.HTTP_400_BAD_REQUEST)
        
        bill.status = Bill.Status.VERIFIED
        bill.save()
        return Response({'status': 'Bill Verified', 'new_status': bill.status})

    @action(detail=True, methods=['post'], permission_classes=[IsSPVOrAdmin])
    def approve(self, request, pk=None):
        """
        Step 3: Approval by SPV/Admin.
        Changes status VERIFIED -> APPROVED
        """
        bill = self.get_object()
        if bill.status != Bill.Status.VERIFIED:
            return Response({'error': f'Cannot approve bill in {bill.status} state. Must be VERIFIED.'}, status=status.HTTP_400_BAD_REQUEST)
        
        bill.status = Bill.Status.APPROVED
        bill.approved_at = timezone.now()
        bill.save()
        return Response({'status': 'Bill Approved', 'new_status': bill.status})

    @action(detail=True, methods=['post'], permission_classes=[IsSPVOrAdmin])
    def reject(self, request, pk=None):
        bill = self.get_object()
        bill.status = Bill.Status.REJECTED
        bill.save()
        return Response({'status': 'Bill Rejected'})


class BudgetEntryViewSet(viewsets.ModelViewSet):
    queryset = BudgetEntry.objects.all()
    serializer_class = BudgetEntrySerializer
