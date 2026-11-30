
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Staff, Student, User
from .models import Notice


class NoticeWorkflowTests(TestCase):
    def setUp(self):
        today = timezone.localdate()

        self.rector_staff = Staff.objects.create(
            full_name="Notice Rector",
            email="notice-rector@example.com",
            phone_number="9888888888",
            employee_number="NOTICE-RECTOR",
            joining_date=today,
        )

        self.rector = User.objects.create_user(
            username="notice.rector",
            password="StrongPass@123",
            staff=self.rector_staff,
            role=User.Role.RECTOR,
        )

        self.assistant_staff = Staff.objects.create(
            full_name="Assistant Rector",
            email="notice-assistant@example.com",
            phone_number="9888888889",
            employee_number="NOTICE-ASSISTANT",
            joining_date=today,
        )

        self.assistant = User.objects.create_user(
            username="notice.assistant",
            password="StrongPass@123",
            staff=self.assistant_staff,
            role=User.Role.ASSISTANT_RECTOR,
        )

        self.notice = Notice.objects.create(
            title="Test notice",
            content="Notice body",
            posted_by=self.rector_staff,
        )

    def test_notice_is_visible_when_active(self):
        response = self.client.get(
            reverse("active_notices")
        )

        self.assertContains(response, "Test notice")

    def test_inactive_notice_is_not_visible_publicly(self):
        self.notice.is_active = False
        self.notice.save(update_fields=["is_active"])

        response = self.client.get(
            reverse("active_notices")
        )

        self.assertNotContains(response, "Test notice")

    def test_rector_can_deactivate_notice_without_deleting_it(self):
        self.client.force_login(self.rector)

        response = self.client.post(
            reverse(
                "deactivate_notice",
                args=[self.notice.pk],
            )
        )

        self.assertRedirects(
            response,
            reverse("manage_notices"),
        )

        self.notice.refresh_from_db()

        self.assertFalse(self.notice.is_active)
        self.assertTrue(
            Notice.objects.filter(pk=self.notice.pk).exists()
        )

    def test_assistant_rector_can_publish_notice(self):
        self.client.force_login(self.assistant)

        response = self.client.post(
            reverse("manage_notices"),
            {
                "title": "Assistant notice",
                "content": "A test announcement.",
            },
        )

        self.assertRedirects(
            response,
            reverse("manage_notices"),
        )

        self.assertTrue(
            Notice.objects.filter(
                title="Assistant notice",
                posted_by=self.assistant_staff,
            ).exists()
        )

    def test_assistant_rector_can_deactivate_notice(self):
        self.client.force_login(self.assistant)

        response = self.client.post(
            reverse(
                "deactivate_notice",
                args=[self.notice.pk],
            )
        )

        self.assertRedirects(
            response,
            reverse("manage_notices"),
        )

        self.notice.refresh_from_db()
        self.assertFalse(self.notice.is_active)

    def test_student_cannot_manage_or_deactivate_notices(self):
        student_profile = Student.objects.create(
            full_name="Notice Student",
            email="notice-student@example.com",
            phone_number="9888888890",
            date_of_birth="2005-01-01",
            roll_number="NOTICE-001",
            degree="BSc CS",
            year_of_study=3,
            guardian_contact="9888888891",
            home_address="Ahmedabad",
            student_status=Student.StudentStatus.ACTIVE,
        )

        student = User.objects.create_user(
            username="notice.student",
            password="StrongPass@123",
            student=student_profile,
            role=User.Role.STUDENT,
        )

        self.client.force_login(student)

        manage_response = self.client.get(
            reverse("manage_notices")
        )

        deactivate_response = self.client.post(
            reverse(
                "deactivate_notice",
                args=[self.notice.pk],
            )
        )

        self.assertEqual(manage_response.status_code, 403)
        self.assertEqual(deactivate_response.status_code, 403)

        self.notice.refresh_from_db()
        self.assertTrue(self.notice.is_active)
