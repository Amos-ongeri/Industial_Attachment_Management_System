from django.contrib import admin

from .models import AttachmentApplication, HostOrganization


@admin.register(HostOrganization)
class HostOrganizationAdmin(admin.ModelAdmin):
    list_display = ('organization', 'name', 'location', 'contact', 'email', 'industry')
    list_filter = ('industry', 'location')
    search_fields = ('organization', 'name', 'location', 'email', 'industry')


@admin.register(AttachmentApplication)
class AttachmentApplicationAdmin(admin.ModelAdmin):
    list_display = (
        'student_name',
        'admission_no',
        'course',
        'host_organization',
        'start_date',
        'status',
    )
    list_filter = ('status', 'course', 'host_organization')
    search_fields = (
        'student_name',
        'admission_no',
        'course',
        'host_organization__organization',
    )
