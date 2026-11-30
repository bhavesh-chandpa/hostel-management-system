
from datetime import timedelta

from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Staff, Student, User
from .models import LeaveApplication


class LeaveWorkflowTests(TestCase):
    def setUp(self):
        self.today = timezone.localdate()

        self.student_profile = Student.objects.create(
            full_name="Leave Student",
            email="leave-student@example.com",
            phone_number="9444444444",
            date_of_birth="2005-01-01",
            roll_number="LEAVE-001",
            degree="BSc CS",
            year_of_study=3,
            guardian_contact="9555555555",
            home_address="Ahmedabad",
            student_status=Student.StudentStatus.ACTIVE,
        )

        self.student = User.objects.create_user(
            username="leave.student",
            password="StrongPass@123",
            student=self.student_profile,
            role=User.Role.STUDENT,
        )

        self.rector_staff = Staff.objects.create(
            full_name="Leave Rector",
            email="leave-rector@example.com",
            phone_number="9666666661",
            employee_number="LEAVE-RECTOR",
            joining_date=self.today,
        )

        self.rector = User.objects.create_user(
            username="leave.rector",
            password="StrongPass@123",
            staff=self.rector_staff,
            role=User.Role.RECTOR,
        )

        self.assistant_staff = Staff.objects.create(
            full_name="Leave Assistant",
            email="leave-assistant@example.com",
            phone_number="9666666662",
            employee_number="LEAVE-ASSISTANT",
            joining_date=self.today,
        )

        self.assistant = User.objects.create_user(
            username="leave.assistant",
            password="StrongPass@123",
            staff=self.assistant_staff,
            role=User.Role.ASSISTANT_RECTOR,
        )

    def create_leave(self):
        return LeaveApplication.objects.create(
            student=self.student_profile,
            reason="Family visit",
            from_date=self.today + timedelta(days=2),
            to_date=self.today + timedelta(days=3),
        )

    def test_student_can_submit_leave(self):
        self.client.force_login(self.student)

        response = self.client.post(
            reverse("apply_leave"),
            {
                "reason": "Family visit",
                "from_date": (
                    self.today + timedelta(days=2)
                ).isoformat(),
                "to_date": (
                    self.today + timedelta(days=3)
                ).isoformat(),
            },
        )

        self.assertRedirects(
            response,
            reverse("student_leave_list"),
        )

        leave = LeaveApplication.objects.get(
            student=self.student_profile
        )

        self.assertEqual(
            leave.status,
            LeaveApplication.LeaveStatus.PENDING,
        )

    def test_end_date_before_start_date_is_rejected(self):
        self.client.force_login(self.student)

        response = self.client.post(
            reverse("apply_leave"),
            {
                "reason": "Invalid dates",
                "from_date": (
                    self.today + timedelta(days=5)
                ).isoformat(),
                "to_date": (
                    self.today + timedelta(days=2)
                ).isoformat(),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(LeaveApplication.objects.exists())

    def test_past_leave_start_date_is_rejected(self):
        self.client.force_login(self.student)

        response = self.client.post(
            reverse("apply_leave"),
            {
                "reason": "Past leave",
                "from_date": (
                    self.today - timedelta(days=2)
                ).isoformat(),
                "to_date": (
                    self.today + timedelta(days=2)
                ).isoformat(),
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertFalse(LeaveApplication.objects.exists())

    def test_rector_can_approve_pending_leave(self):
        leave = self.create_leave()
        self.client.force_login(self.rector)

        response = self.client.post(
            reverse("decide_leave", args=[leave.pk]),
            {"decision": "Approved"},
        )

        self.assertRedirects(
            response,
            reverse("rector_leave_list"),
        )

        leave.refresh_from_db()

        self.assertEqual(
            leave.status,
            LeaveApplication.LeaveStatus.APPROVED,
        )

        self.assertEqual(
            leave.processed_by,
            self.rector_staff,
        )

    def test_rector_can_reject_pending_leave(self):
        leave = self.create_leave()
        self.client.force_login(self.rector)

        response = self.client.post(
            reverse("decide_leave", args=[leave.pk]),
            {"decision": "Rejected"},
        )

        self.assertRedirects(
            response,
            reverse("rector_leave_list"),
        )

        leave.refresh_from_db()

        self.assertEqual(
            leave.status,
            LeaveApplication.LeaveStatus.REJECTED,
        )

        self.assertEqual(
            leave.processed_by,
            self.rector_staff,
        )

    def test_student_cannot_access_rector_leave_list(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("rector_leave_list")
        )

        self.assertEqual(response.status_code, 403)

    def test_assistant_rector_cannot_decide_leave(self):
        leave = self.create_leave()
        self.client.force_login(self.assistant)

        response = self.client.post(
            reverse("decide_leave", args=[leave.pk]),
            {"decision": "Approved"},
        )

        self.assertEqual(response.status_code, 403)

        leave.refresh_from_db()

        self.assertEqual(
            leave.status,
            LeaveApplication.LeaveStatus.PENDING,
        )
