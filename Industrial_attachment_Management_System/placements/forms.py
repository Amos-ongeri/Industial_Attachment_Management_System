from django import forms

from .models import ACTIVE_APPLICATION_STATUSES, AttachmentApplication


class AttachmentApplicationForm(forms.ModelForm):
    class Meta:
        model = AttachmentApplication
        fields = ['student_name', 'admission_no', 'course', 'start_date']
        widgets = {
            'start_date': forms.DateInput(attrs={'type': 'date'}),
        }

    def __init__(self, *args, host_organization, **kwargs):
        self.host_organization = host_organization
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs['class'] = 'form-control'

    def clean_admission_no(self):
        admission_no = self.cleaned_data['admission_no']
        already_applied = AttachmentApplication.objects.filter(
            admission_no=admission_no,
            host_organization=self.host_organization,
            status__in=ACTIVE_APPLICATION_STATUSES,
        ).exists()
        if already_applied:
            raise forms.ValidationError(
                'You already have an active application for this organization.'
            )
        return admission_no


class ApplicationStatusLookupForm(forms.Form):
    admission_no = forms.CharField(
        max_length=30,
        label='Admission number',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['admission_no'].widget.attrs['class'] = 'form-control'
