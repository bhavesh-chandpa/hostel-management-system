
from io import StringIO

from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from accounts.models import Staff, Student, User


class PublicRegistrationTests(TestCase):
    def setUp(self):
        today = timezone.localdate()

        self.rector_staff = Staff.objects.create(
            full_name="Test Rector",
            email="core-rector@example.com",
            phone_number="9000000100",
            employee_number="CORE-RECTOR",
            joining_date=today,
        )

        self.rector = User.objects.create_user(
            username="core.rector",
            password="LocalRector!Pass2026",
            staff=self.rector_staff,
            role=User.Role.RECTOR,
        )

        self.active_student = Student.objects.create(
            full_name="Test Student",
            email="core-student@example.com",
            phone_number="9000000101",
            date_of_birth="2005-01-01",
            roll_number="CORE-001",
            degree="BSc CS",
            year_of_study=3,
            guardian_contact="9000000102",
            home_address="Ahmedabad",
            student_status=Student.StudentStatus.ACTIVE,
        )

        self.student_user = User.objects.create_user(
            username="core.student",
            password="LocalStudent!Pass2026",
            student=self.active_student,
            role=User.Role.STUDENT,
        )

    def create_pending_application(self, suffix):
        return Student.objects.create(
            full_name=f"Applicant {suffix}",
            email=f"applicant-{suffix}@example.com",
            phone_number=f"90000001{suffix}",
            date_of_birth="2005-01-01",
            roll_number=f"APPLICANT-{suffix}",
            degree="BSc CS",
            year_of_study=3,
            guardian_contact="9000000199",
            home_address="Ahmedabad",
            student_status=Student.StudentStatus.PENDING,
        )

    def test_homepage_loads(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Your home away")

    def test_registration_creates_pending_application(self):
        response = self.client.post(
            reverse("register"),
            {
                "full_name": "Applicant Test",
                "email": "applicant@example.com",
                "phone_number": "9000000010",
                "date_of_birth": "2005-01-01",
                "roll_number": "APPLICANT-001",
                "degree": "BSc CS",
                "year_of_study": "3",
                "guardian_contact": "9000000011",
                "home_address": "Ahmedabad",
            },
        )

        self.assertEqual(response.status_code, 200)

        student = Student.objects.get(
            email="applicant@example.com"
        )

        self.assertEqual(
            student.student_status,
            Student.StudentStatus.PENDING,
        )

        self.assertNotIn(
            "_auth_user_id",
            self.client.session,
        )

    def test_demo_seed_command_is_repeatable(self):
        output = StringIO()

        call_command("seed_demo", stdout=output)
        call_command("seed_demo", stdout=output)

        self.assertEqual(
            User.objects.filter(username="demo.rector").count(),
            1,
        )

        self.assertEqual(
            Student.objects.filter(
                roll_number="DEMO-PENDING-001"
            ).count(),
            1,
        )

    def test_rector_login_redirects_to_registration_queue(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "core.rector",
                "password": "LocalRector!Pass2026",
            },
        )

        self.assertRedirects(
            response,
            reverse("registration_requests"),
        )

    def test_student_login_redirects_to_dashboard(self):
        response = self.client.post(
            reverse("login"),
            {
                "username": "core.student",
                "password": "LocalStudent!Pass2026",
            },
        )

        self.assertRedirects(
            response,
            reverse("student_dashboard"),
        )

    def test_student_cannot_access_registration_queue(self):
        self.client.force_login(self.student_user)

        response = self.client.get(
            reverse("registration_requests")
        )

        self.assertEqual(response.status_code, 403)

    def test_unauthenticated_user_is_redirected_to_login(self):
        response = self.client.get(
            reverse("registration_requests")
        )

        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_rector_can_approve_registration(self):
        applicant = self.create_pending_application("002")
        self.client.force_login(self.rector)

        response = self.client.post(
            reverse("review_registration", args=[applicant.pk]),
            {
                "decision": "approve",
                "username": "newresident_2026",
                "temporary_password": "Lemon!Orbit72_Sky",
                "remarks": "Application approved.",
            },
        )

        self.assertRedirects(
            response,
            reverse("registration_requests"),
        )

        applicant.refresh_from_db()

        self.assertEqual(
            applicant.student_status,
            Student.StudentStatus.ACTIVE,
        )

        self.assertEqual(
            applicant.reviewed_by,
            self.rector_staff,
        )

        self.assertIsNotNone(applicant.hostel_admission_date)

        account = User.objects.get(student=applicant)

        self.assertEqual(account.role, User.Role.STUDENT)
        self.assertTrue(
            account.check_password("Lemon!Orbit72_Sky")
        )

    def test_rector_can_reject_registration(self):
        applicant = self.create_pending_application("003")
        self.client.force_login(self.rector)

        response = self.client.post(
            reverse("review_registration", args=[applicant.pk]),
            {
                "decision": "reject",
                "remarks": "Required documents are incomplete.",
            },
        )

        self.assertRedirects(
            response,
            reverse("registration_requests"),
        )

        applicant.refresh_from_db()

        self.assertEqual(
            applicant.student_status,
            Student.StudentStatus.REJECTED,
        )

        self.assertEqual(
            applicant.reviewed_by,
            self.rector_staff,
        )

        self.assertFalse(
            User.objects.filter(student=applicant).exists()
        )

    def test_already_processed_application_cannot_be_approved_again(self):
        applicant = self.create_pending_application("004")
        self.client.force_login(self.rector)

        url = reverse(
            "review_registration",
            args=[applicant.pk],
        )

        data = {
            "decision": "approve",
            "username": "anotherresident",
            "temporary_password": "Lemon!Orbit72_Sky",
            "remarks": "Approved.",
        }

        first_response = self.client.post(url, data)

        self.assertEqual(first_response.status_code, 302)

        second_response = self.client.post(url, data)

        self.assertRedirects(
            second_response,
            reverse("registration_requests"),
        )

        self.assertEqual(
            User.objects.filter(student=applicant).count(),
            1,
        )
