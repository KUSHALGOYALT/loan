from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views


router = DefaultRouter()
router.register(r"projects", views.ProjectViewSet, basename="project")
router.register(r"rulebucket", views.RuleBucketViewSet, basename="rulebucket")
router.register(r"loan-requests", views.LoanRequestViewSet, basename="loanrequest")

urlpatterns = [
    path("", include(router.urls)),
]


