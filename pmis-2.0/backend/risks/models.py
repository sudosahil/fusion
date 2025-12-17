from django.db import models
import uuid

class Risk(models.Model):
    class Impact(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CRITICAL = 'CRITICAL', 'Critical'

    class Probability(models.TextChoices):
        LOW = 'LOW', 'Low'
        MEDIUM = 'MEDIUM', 'Medium'
        HIGH = 'HIGH', 'High'
        CERTAIN = 'CERTAIN', 'Certain'

    class Status(models.TextChoices):
        OPEN = 'OPEN', 'Open'
        MITIGATED = 'MITIGATED', 'Mitigated'
        CLOSED = 'CLOSED', 'Closed'
        REALIZED = 'REALIZED', 'Risk Realized (Issue)'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    project = models.ForeignKey(
        'projects.Project',
        on_delete=models.CASCADE,
        related_name='risks'
    )
    
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    category = models.CharField(max_length=100, help_text="Financial, Technical, Environmental, etc.")
    
    impact = models.CharField(max_length=20, choices=Impact.choices, default=Impact.MEDIUM)
    probability = models.CharField(max_length=20, choices=Probability.choices, default=Probability.MEDIUM)
    score = models.IntegerField(default=0, help_text="Calculated Risk Score (Impact * Probability)")
    
    mitigation_plan = models.TextField(blank=True)
    owner = models.CharField(max_length=255, blank=True)
    
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.OPEN)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        # Naive score calculation mapping
        map_val = {'LOW': 1, 'MEDIUM': 2, 'HIGH': 3, 'CRITICAL': 4, 'CERTAIN': 4}
        p_val = map_val.get(self.probability, 1)
        i_val = map_val.get(self.impact, 1)
        self.score = p_val * i_val
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.title} ({self.status})"
