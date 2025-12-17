from django.db import models

class Project(models.Model):
    STATUS_CHOICES = [
        ('Submitted', 'Submitted'),
        ('Planning', 'Planning'),
        ('In Progress', 'In Progress'),
        ('Completed', 'Completed'),
        ('On Hold', 'On Hold'),
        ('Under Review', 'Under Review'),
    ]

    name = models.CharField(max_length=255)
    code = models.CharField(max_length=50, unique=True, default='PROJ-EXT', help_text="Unique Project Code")
    description = models.TextField(blank=True)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='Planning')

    epc_contractor = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_projects',
        limit_choices_to={'role': 'EPC_Contractor'},
        help_text="The EPC Contractor assigned to this project"
    )
    
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    
    progress = models.FloatField(default=0.0)
    budget = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    spent = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    # Location fields
    lat = models.FloatField(null=True, blank=True)
    lng = models.FloatField(null=True, blank=True)
    address = models.CharField(max_length=500, blank=True)
    
    # Metadata
    manager = models.CharField(max_length=255, blank=True)
    stakeholders = models.JSONField(default=list, blank=True) # Check list of strings
    category = models.CharField(max_length=100, blank=True)
    land_acquisition_status = models.FloatField(default=0.0)

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} ({self.code})"

class Package(models.Model):
    """
    Represents a work package within a project.
    Managed by an Assistant Engineer (AE).
    """
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='packages')
    managed_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        limit_choices_to={'role': 'Assistant_Engineer'},
        related_name='managed_packages'
    )
    
    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    
    status = models.CharField(max_length=50, default='Pending')
    completion_percentage = models.FloatField(default=0.0)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} - {self.project.code}"


class Variation(models.Model):
    """
    Represents a request for variation (Scope/Cost Change).
    Workflow: Requested (Contractor) -> Verified (AE) -> Approved (Admin).
    Approved variations update the Project Budget.
    """
    class Status(models.TextChoices):
        REQUESTED = 'REQUESTED', 'Requested'
        VERIFIED = 'VERIFIED', 'Verified'
        APPROVED = 'APPROVED', 'Approved'
        REJECTED = 'REJECTED', 'Rejected'

    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='variations')
    requested_by = models.ForeignKey(
        'users.User',
        on_delete=models.SET_NULL,
        null=True,
        related_name='requested_variations'
    )
    
    description = models.TextField()
    reason = models.TextField()
    amount = models.DecimalField(max_digits=12, decimal_places=2, help_text="Amount to add to budget (can be negative)")
    
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.REQUESTED)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Variation {self.id} - {self.project.code} ({self.amount})"
