from django.urls import path
from .views import PendingApprovalsView, ProcessApprovalView

urlpatterns = [
    path('pending/', PendingApprovalsView.as_view(), name='pending-approvals'),
    path('process/', ProcessApprovalView.as_view(), name='process-approval'),
]
