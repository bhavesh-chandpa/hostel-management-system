
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from accounts.models import Staff, Student
from .models import Attendance


class AttendanceModelTests(TestCase):
    def setUp(self):
        today = timezone.localdate()

        self.staff = Staff.objects.create(
            full_name="Attendance Rector",
            email="attendance-rector@example.com",
            phone_number="9112223333",
            employee_number="ATTENDANCE-RECTOR",
            joining_date=today,
        )

        self.student = Student.objects.create(
            full_name="Attendance Student",
            email="attendance-student@example.com",
            phone_number="9223334444",
            date_of_birth="2005-01-01",
            roll_number="ATTENDANCE-001",
            degree="BSc CS",
            year_of_study=3,
            guardian_contact="9334445555",
            home_address="Ahmedabad",
            student_status=Student.StudentStatus.ACTIVE,
        )

        self.today = today

    def test_present_attendance_can_be_recorded(self):
        record = Attendance.objects.create(
            student=self.student,
            attendance_date=self.today,
            status=True,
            marked_by=self.staff,
        )

        self.assertTrue(record.status)
        self.assertEqual(record.student, self.student)
        self.assertEqual(record.marked_by, self.staff)

    def test_absent_attendance_can_be_recorded(self):
        record = Attendance.objects.create(
            student=self.student,
            attendance_date=self.today,
            status=False,
            marked_by=self.staff,
        )

        self.assertFalse(record.status)

    def test_duplicate_daily_attendance_is_rejected(self):
        Attendance.objects.create(
            student=self.student,
            attendance_date=self.today,
            status=True,
            marked_by=self.staff,
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Attendance.objects.create(
                    student=self.student,
                    attendance_date=self.today,
                    status=False,
                    marked_by=self.staff,
                )
