from django.db import models
import uuid

class Contract(models.Model):
    """
    Represents a contract linked to a project (e.g., EPC, PMC, etc.).
    """
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        ACTIVE = 'ACTIVE', 'Active'
        CLOSED = 'CLOSED', 'Closed'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='contracts'
    )
    
    vendor_name = models.CharField(max_length=255, help_text="Name of the vendor/contractor company")
    contract_number = models.CharField(max_length=100, unique=True)
    
    value = models.DecimalField(max_digits=14, decimal_places=2, help_text="Total Contract Value")
    
    start_date = models.DateField()
    end_date = models.DateField()
    
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    
    description = models.TextField(blank=True)
    scope_of_work = models.TextField(blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.contract_number} - {self.vendor_name}"
