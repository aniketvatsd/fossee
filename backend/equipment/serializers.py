"""
Serializers for Equipment API.
"""
from rest_framework import serializers
from .models import Dataset


class DatasetSerializer(serializers.ModelSerializer):
    """Full dataset serializer with all fields."""
    
    class Meta:
        model = Dataset
        fields = [
            'id', 'filename', 'uploaded_at', 'total_equipment',
            'avg_flowrate', 'avg_pressure', 'avg_temperature',
            'equipment_distribution', 'equipment_data'
        ]
        read_only_fields = fields


class DatasetListSerializer(serializers.ModelSerializer):
    """Lightweight serializer for dataset history list."""
    
    class Meta:
        model = Dataset
        fields = ['id', 'filename', 'uploaded_at', 'total_equipment']
        read_only_fields = fields


class DatasetSummarySerializer(serializers.ModelSerializer):
    """Serializer for dataset summary/analytics."""
    
    class Meta:
        model = Dataset
        fields = [
            'id', 'filename', 'uploaded_at', 'total_equipment',
            'avg_flowrate', 'avg_pressure', 'avg_temperature',
            'equipment_distribution', 'equipment_data'
        ]
        read_only_fields = fields


class FileUploadSerializer(serializers.Serializer):
    """Serializer for CSV file upload validation."""
    file = serializers.FileField()
    
    def validate_file(self, value):
        """Validate that the uploaded file is a CSV."""
        if not value.name.lower().endswith('.csv'):
            raise serializers.ValidationError("Only CSV files are accepted.")
        
        # Check file size (max 10MB)
        if value.size > 10 * 1024 * 1024:
            raise serializers.ValidationError("File size must not exceed 10MB.")
        
        return value
