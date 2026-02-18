from django import forms
from django.contrib.auth.models import User

from .models import JobApplication, Resume


class RegisterForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, min_length=8)

    class Meta:
        model = User
        fields = ("username", "email", "password")

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user


class ResumeUploadForm(forms.ModelForm):
    class Meta:
        model = Resume
        fields = ("file",)


class JobApplicationForm(forms.ModelForm):
    class Meta:
        model = JobApplication
        fields = (
            "company_name",
            "role",
            "date_applied",
            "status",
            "interview_date",
            "notes",
            "resume",
        )
        widgets = {
            "date_applied": forms.DateInput(attrs={"type": "date"}),
            "interview_date": forms.DateInput(attrs={"type": "date"}),
            "notes": forms.Textarea(attrs={"rows": 3}),
        }

    def __init__(self, *args, **kwargs):
        user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["resume"].queryset = Resume.objects.filter(user=user).order_by("-uploaded_at")
        self.fields["resume"].required = False


