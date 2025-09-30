from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator


class TimestampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class Project(TimestampedModel):
    STATUS_CHOICES = [
        ("draft", "Draft"),
        ("in_review", "In Review"),
        ("approved", "Approved"),
        ("rejected", "Rejected"),
    ]

    name = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="draft")
    geojson_file = models.FileField(upload_to="geojson/", blank=True, null=True)

    def __str__(self) -> str:
        return self.name


class Block(TimestampedModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="blocks")
    identifier = models.CharField(max_length=100)
    area_sq_m = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])
    geometry = models.JSONField(blank=True, null=True)  # Geo as coordinates parsed from KML

    class Meta:
        unique_together = ("project", "identifier")

    def __str__(self) -> str:
        return f"{self.project.name} - {self.identifier}"


class Owner(TimestampedModel):
    OWNER_TYPE_CHOICES = [("individual", "Individual"), ("company", "Company")]
    name = models.CharField(max_length=255)
    owner_type = models.CharField(max_length=20, choices=OWNER_TYPE_CHOICES)
    contact_email = models.EmailField(blank=True)
    contact_phone = models.CharField(max_length=50, blank=True)

    def __str__(self) -> str:
        return self.name


class Ownership(TimestampedModel):
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name="ownerships")
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="ownerships")
    share_percentage = models.DecimalField(
        max_digits=5,
        decimal_places=2,
        validators=[MinValueValidator(0), MaxValueValidator(100)],
    )

    class Meta:
        unique_together = ("block", "owner")


class Department(TimestampedModel):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self) -> str:
        return self.name


class ChecklistItem(TimestampedModel):
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name="checklist_items")
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="checklist_items")
    key = models.CharField(max_length=100)
    value = models.JSONField(blank=True, null=True)  # arbitrary value per item
    is_approved = models.BooleanField(default=False)

    class Meta:
        unique_together = ("department", "project", "key")


class RuleBucket(TimestampedModel):
    department = models.OneToOneField(Department, on_delete=models.CASCADE, related_name="rule_bucket")
    rules = models.JSONField(default=dict, blank=True)  # JSON rules schema


class PaymentPlan(TimestampedModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="payment_plans")
    installment_no = models.PositiveIntegerField()
    percentage = models.DecimalField(max_digits=5, decimal_places=2, validators=[MinValueValidator(0), MaxValueValidator(100)])
    scheduled_date = models.DateField()
    status = models.CharField(max_length=20, default="pending")  # pending, paid, overdue

    class Meta:
        unique_together = ("project", "installment_no")


class LoanRequest(TimestampedModel):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name="loan_requests")
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name="loan_requests")
    owner = models.ForeignKey(Owner, on_delete=models.CASCADE, related_name="loan_requests")
    amount = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(0)])
    status = models.CharField(max_length=20, default="draft")  # draft, in_review, approved, rejected
    remarks = models.TextField(blank=True)

    class Meta:
        indexes = [
            models.Index(fields=["project", "block", "owner"]),
        ]
