from rest_framework import serializers
from . import models


class ProjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = models.Project
        fields = [
            "id",
            "name",
            "description",
            "status",
            "geojson_file",
            "created_at",
            "updated_at",
        ]


