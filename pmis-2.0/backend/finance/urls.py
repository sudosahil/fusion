from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BillViewSet, BudgetEntryViewSet

router = DefaultRouter()
router.register(r'bills', BillViewSet)
router.register(r'budget', BudgetEntryViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
