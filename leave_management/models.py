
from django.db import models


class LeaveApplication(models.Model):
    class LeaveStatus(models.TextChoices):
        PENDING = "Pending", "Pending"
        APPROVED = "Approved", "Approved"
        REJECTED = "Rejected", "Rejected"

    leave_id = models.AutoField(primary_key=True)

    student = models.ForeignKey(
        "accounts.Student",
        on_delete=models.PROTECT,
        db_column="student_id",
        related_name="leave_applications",
    )

    reason = models.CharField(max_length=250)
    from_date = models.DateField()
    to_date = models.DateField()

    status = models.CharField(
        max_length=10,
        choices=LeaveStatus.choices,
        default=LeaveStatus.PENDING,
    )

    applied_at = models.DateTimeField(auto_now_add=True)

    processed_by = models.ForeignKey(
        "accounts.Staff",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_column="processed_by",
        related_name="processed_leave_applications",
    )

    class Meta:
        db_table = "leave_table"
        verbose_name = "Leave Application"
        verbose_name_plural = "Leave Applications"

    def __str__(self):
        return (
            f"Leave #{self.leave_id} - "
            f"{self.student.full_name} - {self.status}"
        )
