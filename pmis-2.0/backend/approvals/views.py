from rest_framework import views, status, permissions
from rest_framework.response import Response
from django.db.models import Q
from finance.models import Bill
from projects.models import Project
from datetime import date

class PendingApprovalsView(views.APIView):
    """
    Aggregates pending approvals from various modules (Bills, Projects, EDMS).
    Mimics v1 Dashboard logic.
    """
    # permission_classes = [permissions.IsAuthenticated] 

    def get(self, request):
        approvals = []
        user = request.user
        
        # 1. Pending Projects (Status='Planning' -> simulating 'Proposed' logic from v1)
        # Assuming 'Planning' projects need approval to move to 'In Progress'
        # In a real scenario, we might check user role here (e.g. if user.role == 'SPV_Official')
        pending_projects = Project.objects.filter(status='Planning')
        for p in pending_projects:
            approvals.append({
                "id": p.id,
                "workflowInstanceId": f"proj-{p.id}",
                "workflowType": "change_request",
                "entityName": f"New Project: {p.name}",
                "projectName": p.name,
                "requestedBy": p.manager or "System",
                "requestedAt": p.created_at,
                "status": "Pending",
                "stepIndex": 1
            })

        # 2. Pending Bills (Status='SUBMITTED')
        pending_bills = Bill.objects.filter(status=Bill.Status.SUBMITTED)
        for b in pending_bills:
            approvals.append({
                "id": b.id,
                "workflowInstanceId": f"bill-{b.id}",
                "workflowType": "cost_variation",
                "entityName": f"Bill #{b.bill_number}",
                "projectName": b.project.name,
                "requestedBy": b.contractor.username if b.contractor else b.project.epc_contractor_name or "Vendor",
                "requestedAt": b.submitted_at,
                "status": "Pending",
                "stepIndex": 2
            })

        return Response(approvals)

class ProcessApprovalView(views.APIView):
    """
    Centralized endpoint to approve/reject items.
    """
    def post(self, request):
        instance_id = request.data.get('workflowInstanceId')
        action = request.data.get('action') # 'approve' or 'reject'
        
        if not instance_id or not action:
            return Response({'error': 'Missing instanceId or action'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            type_prefix, entity_id = instance_id.split('-', 1)
        except ValueError:
            return Response({'error': 'Invalid ID format'}, status=status.HTTP_400_BAD_REQUEST)

        if type_prefix == 'proj':
            try:
                project = Project.objects.get(id=entity_id)
                if action == 'approve':
                    project.status = 'In Progress'
                    project.save()
                    return Response({'message': 'Project approved'})
                elif action == 'reject':
                    project.status = 'On Hold' # Or Rejected
                    project.save()
                    return Response({'message': 'Project rejected'})
            except Project.DoesNotExist:
                return Response({'error': 'Project not found'}, status=404)

        if type_prefix == 'bill':
            try:
                bill = Bill.objects.get(id=entity_id)
                if action == 'approve':
                    bill.status = Bill.Status.APPROVED
                    bill.save()
                    return Response({'message': 'Bill approved'})
                elif action == 'reject':
                    bill.status = Bill.Status.REJECTED
                    bill.save()
                    return Response({'message': 'Bill rejected'})
            except Bill.DoesNotExist:
                return Response({'error': 'Bill not found'}, status=404)

        return Response({'error': 'Unknown entity type'}, status=400)
