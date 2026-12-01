from django.db import models


ACTIVE_APPLICATION_STATUSES = ('Pending', 'Approved')


class HostOrganization(models.Model):
    organization = models.CharField(max_length=150, verbose_name='Organization')
    name = models.CharField(max_length=120, verbose_name='Contact name')
    location = models.CharField(max_length=150)
    contact = models.CharField(max_length=30)
    email = models.EmailField(max_length=254)
    industry = models.CharField(max_length=100)

    class Meta:
        ordering = ['organization', 'name']
        verbose_name = 'host organization'
        verbose_name_plural = 'host organizations'

    def __str__(self):
        return self.organization


class AttachmentApplication(models.Model):
    class Status(models.TextChoices):
        PENDING = 'Pending', 'Pending'
        APPROVED = 'Approved', 'Approved'
        REJECTED = 'Rejected', 'Rejected'

    student_name = models.CharField(max_length=150)
    admission_no = models.CharField(max_length=30, db_index=True)
    course = models.CharField(max_length=120)
    host_organization = models.ForeignKey(
        HostOrganization,
        on_delete=models.PROTECT,
        related_name='applications',
    )
    start_date = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.PENDING,
    )

    class Meta:
        ordering = ['-id']
        verbose_name = 'attachment application'
        verbose_name_plural = 'attachment applications'
        constraints = [
            models.UniqueConstraint(
                fields=['admission_no', 'host_organization'],
                condition=models.Q(status__in=ACTIVE_APPLICATION_STATUSES),
                name='uniq_active_app_per_student_host',
            ),
        ]

    def __str__(self):
        return f'{self.student_name} ({self.admission_no})'
