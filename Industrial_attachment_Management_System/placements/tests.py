from datetime import date

from django.contrib import admin
from django.db import IntegrityError, transaction
from django.test import TestCase
from django.urls import reverse

from .admin import AttachmentApplicationAdmin, HostOrganizationAdmin
from .models import AttachmentApplication, HostOrganization


class PlacementWorkflowTests(TestCase):
    def setUp(self):
        self.organization = HostOrganization.objects.create(
            organization='Example Industries',
            name='Jane Contact',
            location='Nairobi',
            contact='0700000000',
            email='placements@example.com',
            industry='Manufacturing',
        )

    def test_listing_shows_organization_and_application_link(self):
        response = self.client.get(reverse('placements:organization_list'))

        self.assertContains(response, 'Example Industries')
        self.assertContains(
            response,
            reverse('placements:apply', args=[self.organization.pk]),
        )

    def test_valid_submission_uses_selected_host_and_pending_status(self):
        response = self.client.post(
            reverse('placements:apply', args=[self.organization.pk]),
            {
                'student_name': 'Alex Student',
                'admission_no': 'STU-001',
                'course': 'Engineering',
                'start_date': '2027-01-15',
                'status': AttachmentApplication.Status.APPROVED,
            },
            follow=True,
        )

        application = AttachmentApplication.objects.get(admission_no='STU-001')
        self.assertRedirects(response, reverse('placements:organization_list'))
        self.assertEqual(application.host_organization, self.organization)
        self.assertEqual(application.status, AttachmentApplication.Status.PENDING)
        self.assertEqual(application.start_date, date(2027, 1, 15))
        self.assertContains(response, 'Your attachment application was submitted successfully.')

    def test_invalid_submission_is_not_saved_and_shows_errors(self):
        response = self.client.post(
            reverse('placements:apply', args=[self.organization.pk]),
            {
                'student_name': '',
                'admission_no': 'STU-002',
                'course': 'Engineering',
                'start_date': 'not-a-date',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.context['form'].errors)
        self.assertFalse(AttachmentApplication.objects.exists())

    def test_student_cannot_submit_another_active_application_to_same_host(self):
        AttachmentApplication.objects.create(
            student_name='Alex Student',
            admission_no='STU-004',
            course='Engineering',
            host_organization=self.organization,
            start_date=date(2027, 1, 15),
        )

        response = self.client.post(
            reverse('placements:apply', args=[self.organization.pk]),
            {
                'student_name': 'Alex Student',
                'admission_no': 'STU-004',
                'course': 'Engineering',
                'start_date': '2027-02-01',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'already have an active application')
        self.assertEqual(AttachmentApplication.objects.count(), 1)

    def test_student_can_reapply_after_previous_application_is_rejected(self):
        AttachmentApplication.objects.create(
            student_name='Alex Student',
            admission_no='STU-005',
            course='Engineering',
            host_organization=self.organization,
            start_date=date(2027, 1, 15),
            status=AttachmentApplication.Status.REJECTED,
        )

        response = self.client.post(
            reverse('placements:apply', args=[self.organization.pk]),
            {
                'student_name': 'Alex Student',
                'admission_no': 'STU-005',
                'course': 'Engineering',
                'start_date': '2027-02-01',
            },
            follow=True,
        )

        self.assertRedirects(response, reverse('placements:organization_list'))
        self.assertContains(response, 'Your attachment application was submitted successfully.')
        self.assertEqual(
            AttachmentApplication.objects.filter(admission_no='STU-005').count(),
            2,
        )
        self.assertEqual(
            AttachmentApplication.objects.get(
                admission_no='STU-005',
                status=AttachmentApplication.Status.PENDING,
            ).host_organization,
            self.organization,
        )

    def test_database_rejects_duplicate_active_application(self):
        AttachmentApplication.objects.create(
            student_name='Alex Student',
            admission_no='STU-006',
            course='Engineering',
            host_organization=self.organization,
            start_date=date(2027, 1, 15),
        )

        with self.assertRaises(IntegrityError):
            with transaction.atomic():
                AttachmentApplication.objects.create(
                    student_name='Alex Student',
                    admission_no='STU-006',
                    course='Engineering',
                    host_organization=self.organization,
                    start_date=date(2027, 2, 1),
                )

    def test_status_tracking_returns_matching_applications(self):
        application = AttachmentApplication.objects.create(
            student_name='Alex Student',
            admission_no='STU-003',
            course='Engineering',
            host_organization=self.organization,
            start_date=date(2027, 1, 15),
            status=AttachmentApplication.Status.APPROVED,
        )

        response = self.client.post(
            reverse('placements:track_application'),
            {'admission_no': application.admission_no},
        )

        self.assertContains(response, 'Approved')
        self.assertContains(response, 'Example Industries')

    def test_models_are_registered_with_useful_admin_columns(self):
        self.assertTrue(admin.site.is_registered(HostOrganization))
        self.assertTrue(admin.site.is_registered(AttachmentApplication))
        self.assertEqual(
            HostOrganizationAdmin.list_display,
            ('organization', 'name', 'location', 'contact', 'email', 'industry'),
        )
        self.assertIn('status', AttachmentApplicationAdmin.list_display)
