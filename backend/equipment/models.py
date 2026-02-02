"""
Models for Chemical Equipment Parameter Visualizer.
"""
import uuid
from django.db import models


class Dataset(models.Model):
    """
    Represents an uploaded CSV dataset with computed analytics.
    Only the last 5 datasets are retained.
    """
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    filename = models.CharField(max_length=255)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    # Analytics fields
    total_equipment = models.IntegerField(default=0)
    avg_flowrate = models.FloatField(default=0.0)
    avg_pressure = models.FloatField(default=0.0)
    avg_temperature = models.FloatField(default=0.0)
    
    # Equipment type distribution stored as JSON
    # Format: {"Pump": 10, "Valve": 5, "Heat Exchanger": 3, ...}
    equipment_distribution = models.JSONField(default=dict)
    
    # Raw data for charts (stored as JSON for flexibility)
    # Format: [{"name": "...", "type": "...", "flowrate": ..., "pressure": ..., "temperature": ...}, ...]
    equipment_data = models.JSONField(default=list)
    
    class Meta:
        ordering = ['-uploaded_at']
        verbose_name = 'Dataset'
        verbose_name_plural = 'Datasets'
    
    def __str__(self):
        return f"{self.filename} ({self.uploaded_at.strftime('%Y-%m-%d %H:%M')})"
    
    def save(self, *args, **kwargs):
        """Override save to enforce max 5 datasets rule."""
        super().save(*args, **kwargs)
        self._cleanup_old_datasets()
    
    @classmethod
    def _cleanup_old_datasets(cls):
        """Delete datasets beyond the 5 most recent."""
        datasets = cls.objects.all().order_by('-uploaded_at')
        if datasets.count() > 5:
            # Get IDs of datasets to delete
            ids_to_delete = list(datasets.values_list('id', flat=True)[5:])
            cls.objects.filter(id__in=ids_to_delete).delete()
