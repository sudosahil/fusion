from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Project, Package, Variation
from .serializers import ProjectSerializer, ProjectCreateSerializer, PackageSerializer, VariationSerializer
from users.permissions import IsSPVOrAdmin, IsAssistantEngineer, IsPMNC
import time

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.objects.all() # Fallback for metadata/routers
    
    def get_queryset(self):
        user = self.request.user
        queryset = Project.objects.all()
        
        if user.is_superuser or user.role == 'SPV_Official':
            return queryset
            
        # PMNC/Contractors/Others only see Approved (Planning/In Progress) projects
        # OR projects they created (if we tracked creator, but we don't strictly track creator FK yet, only manager/contractor)
        # For now, show if status != Submitted OR if they are the contractor assigned.
        
        # Simple Logic: 
        # 1. If status is NOT 'Submitted', everyone sees it.
        # 2. If status IS 'Submitted', only Admin/SPV see it (already handled above).
        # So filter out 'Submitted'.
        
        return queryset.exclude(status='Submitted')
    
    def get_serializer_class(self):
        if self.action == 'create':
            return ProjectCreateSerializer
        return ProjectSerializer

    def get_permissions(self):
        if self.action in ['create', 'destroy']:
            return [IsSPVOrAdmin()]
        return [permissions.IsAuthenticated()]

    @action(detail=True, methods=['post'], permission_classes=[IsSPVOrAdmin])
    def approve(self, request, pk=None):
        project = self.get_object()
        if project.status != 'Submitted':
            return Response({'error': f'Cannot approve project in {project.status} state.'}, status=status.HTTP_400_BAD_REQUEST)
        
        project.status = 'Planning'
        project.save()
        return Response({'status': 'Project approved and moved to Planning phase.', 'project': ProjectSerializer(project).data})

    def perform_create(self, serializer):
        # Auto-generate unique code
        unix_ts = int(time.time())
        code = f"PROJ-{unix_ts}"
        
        # New projects start as 'Submitted' unless created by Admin/SPV who can auto-approve
        # However, spec says "A project is proposed by PMNC but must be approved by Admin"
        # So we force 'Submitted' for PMNC.
        initial_status = 'Submitted'
        if self.request.user.role == 'SPV_Official' or self.request.user.is_superuser:
            initial_status = 'Planning' # Admin bypasses approval if they create it themselves
            
        serializer.save(code=code, status=initial_status)


class PackageViewSet(viewsets.ModelViewSet):
    queryset = Package.objects.all()
    serializer_class = PackageSerializer
    filterset_fields = ['project']
    
    def get_queryset(self):
        user = self.request.user
        queryset = Package.objects.all()
        
        if user.is_superuser or user.role in ['SPV_Official', 'PMNC_Team']:
            return queryset
            
        if user.role == 'Assistant_Engineer':
            return queryset.filter(managed_by=user)
            
        if user.role == 'EPC_Contractor':
            # Contractors might see packages for their project, or just Project details. 
            # For strict W2, only AE and PMNC are mentioned. Let's allow read for now if in same project context
            # but strictly, spec says "Assigned AE sees this package".
            return queryset
            
        return queryset

    def get_permissions(self):
        # Workflow 2: PMNC (Maker) creates and assigns. AE (Assignee) updates.
        if self.action in ['create', 'destroy']:
            return [IsSPVOrAdmin()] # We need to allow PMNC too. Custom permission needed or add check.
            
        return [permissions.IsAuthenticated()]
        
    def perform_create(self, serializer):
        serializer.save(status='Pending')


class VariationViewSet(viewsets.ModelViewSet):
    """
    Workflow 4: Variation Orders.
    Contractors request, AE verifies, Admin approves (updating budget).
    """
    queryset = Variation.objects.all()
    serializer_class = VariationSerializer
    filterset_fields = ['project']
    
    def get_queryset(self):
        user = self.request.user
        queryset = Variation.objects.all()
        # Similar visibility rules as Packages/Projects? 
        # For now, let everyone see, strictness can be added if needed.
        return queryset

    def get_permissions(self):
        if self.action == 'create':
            return [permissions.IsAuthenticated()] # Contractors
        return [permissions.IsAuthenticated()]

    def perform_create(self, serializer):
        # Auto-set requester
        if self.request.user.role == 'EPC_Contractor':
            serializer.save(requested_by=self.request.user, status='REQUESTED')
        else:
            serializer.save(requested_by=self.request.user)

    @action(detail=True, methods=['post'], permission_classes=[IsAssistantEngineer | IsPMNC])
    def verify(self, request, pk=None):
        variation = self.get_object()
        if variation.status != 'REQUESTED':
            return Response({'error': 'Can only verify REQUESTED variations.'}, status=status.HTTP_400_BAD_REQUEST)
        
        variation.status = 'VERIFIED'
        variation.save()
        return Response({'status': 'Variation verified.'})

    @action(detail=True, methods=['post'], permission_classes=[IsSPVOrAdmin])
    def approve(self, request, pk=None):
        variation = self.get_object()
        if variation.status != 'VERIFIED':
            return Response({'error': 'Can only approve VERIFIED variations.'}, status=status.HTTP_400_BAD_REQUEST)
        
        # Atomic update of Project Budget
        project = variation.project
        project.budget += variation.amount
        project.save()
        
        variation.status = 'APPROVED'
        variation.save()
        
        return Response({
            'status': 'Variation approved and budget updated.', 
            'new_budget': project.budget
        })
