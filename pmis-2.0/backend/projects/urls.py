from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'packages', views.PackageViewSet)
router.register(r'variations', views.VariationViewSet)
router.register(r'', views.ProjectViewSet)

urlpatterns = [
    path('', include(router.urls)),
]
