from rest_framework import serializers
from .models import Project, Package, Variation
from users.serializers import UserSerializer # Assuming exists, else simple serializer

class VariationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Variation
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at', 'status', 'requested_by')

class PackageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Package
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

class ProjectSerializer(serializers.ModelSerializer):
    packages = PackageSerializer(many=True, read_only=True)
    
    class Meta:
        model = Project
        fields = '__all__'
        read_only_fields = ('code', 'created_at', 'updated_at', 'budget', 'spent', 'progress')

class ProjectCreateSerializer(serializers.ModelSerializer):
    """
    Serializer specifically for project creation.
    Allows setting the EPC Contractor.
    """
    class Meta:
        model = Project
        fields = ('id', 'code', 'status', 'name', 'description', 'start_date', 'end_date', 'epc_contractor', 'budget', 'address', 'category')
        read_only_fields = ('id', 'code', 'status')
