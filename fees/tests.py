
from decimal import Decimal

from django.db import IntegrityError, transaction
from django.test import TestCase
from django.utils import timezone

from accounts.models import Staff, Student
from .models import FeeStructure, Payment


class FeeModelTests(TestCase):
    def setUp(self):
        today = timezone.localdate()

        self.staff = Staff.objects.create(
            full_name="Fee Administrator",
            email="fee-admin@example.com",
            phone_number="9445556666",
            employee_number="FEE-ADMIN",
            joining_date=today,
        )

        self.student = Student.objects.create(
            full_name="Fee Student",
            email="fee-student@example.com",
            phone_number="9556667777",
            date_of_birth="2005-01-01",
            roll_number="FEE-001",
            degree="BSc CS",
            year_of_study=3,
            guardian_contact="9667778888",
            home_address="Ahmedabad",
            student_status=Student.StudentStatus.ACTIVE,
        )

        self.fee_structure = FeeStructure.objects.create(
            amount=Decimal("5000.00"),
            effective_from=today,
            updated_by=self.staff,
        )

    def test_fee_structure_can_be_created(self):
        self.assertEqual(
            self.fee_structure.amount,
            Decimal("5000.00"),
        )

        self.assertEqual(
            self.fee_structure.updated_by,
            self.staff,
        )

    def test_payment_can_be_recorded(self):
        payment = Payment.objects.create(
            student=self.student,
            fee_structure=self.fee_structure,
            due_date=self.fee_structure.effective_from,
            amount_paid=Decimal("5000.00"),
            payment_date=timezone.now(),
            receipt_number="FEE-RECEIPT-001",
        )

        self.assertEqual(payment.student, self.student)

        self.assertEqual(
            payment.fee_structure,
            self.fee_structure,
        )

        self.assertEqual(
            payment.amount_paid,
            Decimal("5000.00"),
        )

        self.assertEqual(
            payment.receipt_number,
            "FEE-RECEIPT-001",
        )

    def test_payment_amount_defaults_to_zero(self):
        payment = Payment.objects.create(
            student=self.student,
            fee_structure=self.fee_structure,
            due_date=self.fee_structure.effective_from,
        )

        self.assertEqual(
            payment.amount_paid,
            Decimal("0.00"),
        )

        self.assertIsNone(payment.payment_date)
        self.assertIsNone(payment.receipt_number)

    def test_receipt_number_must_be_unique(self):
        Payment.objects.create(
            student=self.student,
            fee_structure=self.fee_structure,
            due_date=self.fee_structure.effective_from,
            receipt_number="FEE-RECEIPT-002",
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                Payment.objects.create(
                    student=self.student,
                    fee_structure=self.fee_structure,
                    due_date=self.fee_structure.effective_from,
                    receipt_number="FEE-RECEIPT-002",
                )
