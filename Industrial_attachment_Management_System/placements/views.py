from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render

from .forms import AttachmentApplicationForm, ApplicationStatusLookupForm
from .models import ACTIVE_APPLICATION_STATUSES, AttachmentApplication, HostOrganization


def organization_list(request):
    organizations = HostOrganization.objects.all()
    return render(
        request,
        'placements/organization_list.html',
        {'organizations': organizations},
    )


def apply_to_organization(request, organization_id):
    organization = get_object_or_404(HostOrganization, pk=organization_id)

    if request.method == 'POST':
        form = AttachmentApplicationForm(
            request.POST,
            host_organization=organization,
        )
        if form.is_valid():
            application = form.save(commit=False)
            application.host_organization = organization
            try:
                with transaction.atomic():
                    application.save()
            except IntegrityError:
                duplicate_exists = AttachmentApplication.objects.filter(
                    admission_no=application.admission_no,
                    host_organization=organization,
                    status__in=ACTIVE_APPLICATION_STATUSES,
                ).exists()
                if not duplicate_exists:
                    raise
                form.add_error(
                    'admission_no',
                    'You already have an active application for this organization.',
                )
            else:
                messages.success(request, 'Your attachment application was submitted successfully.')
                return redirect('placements:organization_list')
    else:
        form = AttachmentApplicationForm(host_organization=organization)

    return render(
        request,
        'placements/application_form.html',
        {'form': form, 'organization': organization},
    )


def track_application(request):
    form = ApplicationStatusLookupForm(
        request.POST if request.method == 'POST' else None
    )
    applications = None

    if request.method == 'POST' and form.is_valid():
        applications = AttachmentApplication.objects.filter(
            admission_no=form.cleaned_data['admission_no']
        ).select_related('host_organization')

    return render(
        request,
        'placements/application_status.html',
        {'form': form, 'applications': applications},
    )
