from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Project, Department, LoanRequest
from .serializers import ProjectSerializer
from .services import ApprovalService

class ProjectViewSet(viewsets.ModelViewSet):
    queryset = Project.queryset = Project.objects.all().order_by("-created_at")
    serializer_class = ProjectSerializer

    @action(detail=True, methods=["get"], url_path="blocks")
    def blocks(self, request, pk=None):
        project = self.get_object()
        data = [
            {
                "id": b.id,
                "identifier": b.identifier,
                "area_sq_m": str(b.area_sq_m),
            }
            for b in project.blocks.all()
        ]
        return Response(data)


class RuleBucketViewSet(viewsets.ViewSet):
    @action(detail=True, methods=["post"], url_path="evaluate", url_name="evaluate")
    def evaluate(self, request, pk=None):
        try:
            department = Department.objects.get(pk=pk)
        except Department.DoesNotExist:
            return Response({"detail": "Department not found"}, status=status.HTTP_404_NOT_FOUND)
        project_id = request.data.get("project_id")
        if not project_id:
            return Response({"detail": "project_id required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            project = Project.objects.get(pk=project_id)
        except Project.DoesNotExist:
            return Response({"detail": "Project not found"}, status=status.HTTP_404_NOT_FOUND)
        result = ApprovalService.evaluate_department_rules(project, department)
        return Response(result)


class LoanRequestViewSet(viewsets.ViewSet):
    @action(detail=True, methods=["post"], url_path="approve", url_name="approve")
    def approve(self, request, pk=None):
        try:
            lr = LoanRequest.objects.get(pk=pk)
        except LoanRequest.DoesNotExist:
            return Response({"detail": "LoanRequest not found"}, status=status.HTTP_404_NOT_FOUND)
        result = ApprovalService.approve_loan_request(lr)
        return Response(result)
