from django.db import models
import uuid
from django.conf import settings

class Bill(models.Model):
    """
    Represents a financial bill (RA Bill, Misc Bill).
    Linked to a Project and optionally a Contractor (User).
    """
    class Status(models.TextChoices):
        DRAFT = 'DRAFT', 'Draft'
        SUBMITTED = 'SUBMITTED', 'Submitted' # Submitted by Contractor
        VERIFIED = 'VERIFIED', 'Verified'   # Verified by AE/PMNC
        APPROVED = 'APPROVED', 'Approved'   # Approved by SPV/Admin
        REJECTED = 'REJECTED', 'Rejected'
        PAID = 'PAID', 'Paid'

    class BillType(models.TextChoices):
        RA = 'RA', 'Running Account (RA)'
        MISC = 'MISC', 'Miscellaneous (Reimbursement, etc.)'
        MOBILIZATION = 'MOBILIZATION', 'Mobilization Advance'
        GST = 'GST', 'GST Reimbursement'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    
    # Links
    project = models.ForeignKey(
        'projects.Project', 
        on_delete=models.CASCADE,
        related_name='bills'
    )
    contractor = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='bills',
        help_text="The contractor (User) submitting this bill"
    )

    # Bill Details
    bill_number = models.CharField(max_length=100)
    bill_date = models.DateField()
    bill_type = models.CharField(max_length=20, choices=BillType.choices, default=BillType.RA)
    description = models.TextField(blank=True)

    # Financials
    gross_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    gst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    # Deductions
    tds_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    labour_cess_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    retention_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    other_deductions = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)
    
    # Net
    net_payable_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0.00)

    # Workflow
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.DRAFT)
    submitted_at = models.DateTimeField(null=True, blank=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.bill_number} - {self.project.name}"


class BudgetEntry(models.Model):
    """
    Budget allocation/tracking for projects.
    """
    class Category(models.TextChoices):
        CIVIL = 'CIVIL', 'Civil Works'
        ELECTRICAL = 'ELECTRICAL', 'Electrical'
        LAND = 'LAND', 'Land Acquisition'
        CONSULTANCY = 'CONSULTANCY', 'Consultancy'
        CONTINGENCY = 'CONTINGENCY', 'Contingency'
        OTHER = 'OTHER', 'Other'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='budget_entries'
    )
    
    category = models.CharField(max_length=50, choices=Category.choices, default=Category.OTHER)
    description = models.CharField(max_length=255)
    
    allocated_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    utilized_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0.00)
    
    fiscal_year = models.CharField(max_length=9, blank=True, help_text="e.g. 2024-2025")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.project.name} - {self.category} ({self.fiscal_year})"
