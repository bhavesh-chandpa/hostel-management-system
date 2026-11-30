
from django.core.validators import MinValueValidator
from django.db import models


class Room(models.Model):
    STATUS_CHOICES = [
        (True, "Active"),
        (False, "Under Maintenance"),
    ]

    room_number = models.IntegerField(primary_key=True)

    capacity = models.SmallIntegerField(
        validators=[MinValueValidator(1)]
    )

    status = models.BooleanField(
        choices=STATUS_CHOICES,
        default=True,
    )

    class Meta:
        db_table = "room_table"
        verbose_name = "Room"
        verbose_name_plural = "Rooms"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(capacity__gte=1),
                name="room_capacity_positive",
            )
        ]

    def __str__(self):
        return f"Room {self.room_number}"


class RoomAllocation(models.Model):
    class RequestStatus(models.TextChoices):
        PENDING = "Pending", "Pending"
        APPROVED = "Approved", "Approved"
        REJECTED = "Rejected", "Rejected"

    allocation_id = models.AutoField(primary_key=True)

    student = models.ForeignKey(
        "accounts.Student",
        on_delete=models.PROTECT,
        db_column="student_id",
        related_name="room_allocations",
    )

    room_number = models.ForeignKey(
        Room,
        on_delete=models.PROTECT,
        to_field="room_number",
        db_column="room_number",
        related_name="allocations",
    )

    bed_number = models.CharField(max_length=10)

    decided_by = models.ForeignKey(
        "accounts.Staff",
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        db_column="decided_by",
        related_name="decided_allocations",
    )

    allocated_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    request_reason = models.CharField(
        max_length=500,
        null=True,
        blank=True,
    )

    request_status = models.CharField(
        max_length=10,
        choices=RequestStatus.choices,
        null=True,
        blank=True,
    )

    request_submitted_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    reviewed_at = models.DateTimeField(
        null=True,
        blank=True,
    )

    is_current = models.BooleanField(default=False)

    class Meta:
        db_table = "room_allocation_table"
        verbose_name = "Room Allocation"
        verbose_name_plural = "Room Allocations"

    def __str__(self):
        return (
            f"{self.student.full_name} - "
            f"Room {self.room_number_id}"
        )
