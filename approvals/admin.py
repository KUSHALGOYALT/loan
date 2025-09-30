from django.contrib import admin
from .models import Project, Block, Owner, Ownership, Department, ChecklistItem, RuleBucket, PaymentPlan, LoanRequest


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "status", "created_at")
    search_fields = ("name",)


@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    list_display = ("id", "project", "identifier", "area_sq_m")
    list_filter = ("project",)


@admin.register(Owner)
class OwnerAdmin(admin.ModelAdmin):
    list_display = ("id", "name", "owner_type")
    search_fields = ("name",)


@admin.register(Ownership)
class OwnershipAdmin(admin.ModelAdmin):
    list_display = ("id", "block", "owner", "share_percentage")


@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ("id", "name")


@admin.register(ChecklistItem)
class ChecklistItemAdmin(admin.ModelAdmin):
    list_display = ("id", "project", "department", "key", "is_approved")
    list_filter = ("department", "project", "is_approved")


@admin.register(RuleBucket)
class RuleBucketAdmin(admin.ModelAdmin):
    list_display = ("id", "department", "updated_at")


@admin.register(PaymentPlan)
class PaymentPlanAdmin(admin.ModelAdmin):
    list_display = ("id", "project", "installment_no", "percentage", "status")


@admin.register(LoanRequest)
class LoanRequestAdmin(admin.ModelAdmin):
    list_display = ("id", "project", "block", "owner", "amount", "status")
