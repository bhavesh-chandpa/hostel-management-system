
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Staff, Student, User
from .models import Complaint


class ComplaintWorkflowTests(TestCase):
    def setUp(self):
        today = timezone.localdate()

        self.student_profile = Student.objects.create(
            full_name="Complaint Student",
            email="complaint-student@example.com",
            phone_number="9666666666",
            date_of_birth="2005-01-01",
            roll_number="COMPLAINT-001",
            degree="BSc CS",
            year_of_study=3,
            guardian_contact="9777777777",
            home_address="Ahmedabad",
            student_status=Student.StudentStatus.ACTIVE,
        )

        self.student = User.objects.create_user(
            username="complaint.student",
            password="StrongPass@123",
            student=self.student_profile,
            role=User.Role.STUDENT,
        )

        self.rector_staff = Staff.objects.create(
            full_name="Complaint Rector",
            email="complaint-rector@example.com",
            phone_number="9777777771",
            employee_number="COMPLAINT-RECTOR",
            joining_date=today,
        )

        self.rector = User.objects.create_user(
            username="complaint.rector",
            password="StrongPass@123",
            staff=self.rector_staff,
            role=User.Role.RECTOR,
        )

        self.assistant_staff = Staff.objects.create(
            full_name="Complaint Assistant",
            email="complaint-assistant@example.com",
            phone_number="9777777772",
            employee_number="COMPLAINT-ASSISTANT",
            joining_date=today,
        )

        self.assistant = User.objects.create_user(
            username="complaint.assistant",
            password="StrongPass@123",
            staff=self.assistant_staff,
            role=User.Role.ASSISTANT_RECTOR,
        )

    def create_complaint(self, status=None):
        return Complaint.objects.create(
            student=self.student_profile,
            subject="Water supply",
            description="Please check the water supply.",
            status=status or Complaint.ComplaintStatus.SUBMITTED,
        )

    def test_student_can_submit_complaint(self):
        self.client.force_login(self.student)

        response = self.client.post(
            reverse("submit_complaint"),
            {
                "subject": "Water supply",
                "description": (
                    "Water supply is not working on the floor."
                ),
            },
        )

        self.assertRedirects(
            response,
            reverse("student_complaints"),
        )

        self.assertTrue(
            Complaint.objects.filter(
                student=self.student_profile
            ).exists()
        )

    def test_rector_can_respond_and_resolve_complaint(self):
        complaint = self.create_complaint()
        self.client.force_login(self.rector)

        response = self.client.post(
            reverse(
                "respond_complaint",
                args=[complaint.pk],
            ),
            {
                "status": "Resolved",
                "response": "The maintenance issue has been fixed.",
            },
        )

        self.assertRedirects(
            response,
            reverse("rector_complaints"),
        )

        complaint.refresh_from_db()

        self.assertEqual(
            complaint.status,
            Complaint.ComplaintStatus.RESOLVED,
        )

        self.assertEqual(
            complaint.resolved_by,
            self.rector_staff,
        )

        self.assertTrue(complaint.response)

    def test_complaint_cannot_be_closed_without_response(self):
        complaint = self.create_complaint()
        self.client.force_login(self.rector)

        response = self.client.post(
            reverse(
                "respond_complaint",
                args=[complaint.pk],
            ),
            {
                "status": "Resolved",
                "response": "",
            },
        )

        self.assertEqual(response.status_code, 200)

        complaint.refresh_from_db()

        self.assertEqual(
            complaint.status,
            Complaint.ComplaintStatus.SUBMITTED,
        )

        self.assertIsNone(complaint.resolved_by)
        self.assertFalse(complaint.response)

    def test_student_cannot_access_rector_complaints(self):
        self.client.force_login(self.student)

        response = self.client.get(
            reverse("rector_complaints")
        )

        self.assertEqual(response.status_code, 403)

    def test_assistant_rector_cannot_access_rector_complaints(self):
        self.client.force_login(self.assistant)

        response = self.client.get(
            reverse("rector_complaints")
        )

        self.assertEqual(response.status_code, 403)

    def test_closed_complaint_cannot_be_modified(self):
        complaint = self.create_complaint(
            Complaint.ComplaintStatus.RESOLVED
        )
        complaint.response = "Already resolved."
        complaint.resolved_by = self.rector_staff
        complaint.save()

        self.client.force_login(self.rector)

        response = self.client.post(
            reverse(
                "respond_complaint",
                args=[complaint.pk],
            ),
            {
                "status": "In Progress",
                "response": "Trying to reopen this complaint.",
            },
        )

        self.assertRedirects(
            response,
            reverse("rector_complaints"),
        )

        complaint.refresh_from_db()

        self.assertEqual(
            complaint.status,
            Complaint.ComplaintStatus.RESOLVED,
        )

        self.assertEqual(
            complaint.response,
            "Already resolved.",
        )
