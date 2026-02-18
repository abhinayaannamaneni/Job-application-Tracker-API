from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.db.models import Count
from django.http import HttpRequest, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import JobApplication, Resume
from .web_forms import JobApplicationForm, RegisterForm, ResumeUploadForm


class WebLoginView(LoginView):
    template_name = "auth/login.html"


class WebLogoutView(LogoutView):
    pass


def register_page(request: HttpRequest) -> HttpResponse:
    if request.user.is_authenticated:
        return redirect("dashboard")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect("dashboard")
    else:
        form = RegisterForm()

    return render(request, "auth/register.html", {"form": form})


@login_required
def dashboard_page(request: HttpRequest) -> HttpResponse:
    qs = JobApplication.objects.filter(user=request.user)
    total_jobs = qs.count()
    interviews = qs.filter(status=JobApplication.STATUS_INTERVIEW).count()
    offers = qs.filter(status=JobApplication.STATUS_OFFER).count()

    monthly = (
        qs.values("date_applied__year", "date_applied__month")
        .annotate(count=Count("id"))
        .order_by("date_applied__year", "date_applied__month")
    )
    labels = [f'{row["date_applied__year"]}-{row["date_applied__month"]:02d}' for row in monthly]
    values = [row["count"] for row in monthly]

    return render(
        request,
        "dashboard.html",
        {
            "total_jobs": total_jobs,
            "interviews": interviews,
            "offers": offers,
            "labels": labels,
            "values": values,
        },
    )


@login_required
def job_list_page(request: HttpRequest) -> HttpResponse:
    qs = JobApplication.objects.filter(user=request.user)

    q = request.GET.get("q")
    if q:
        qs = qs.filter(company_name__icontains=q) | qs.filter(role__icontains=q)

    status_param = request.GET.get("status")
    if status_param:
        qs = qs.filter(status=status_param)

    return render(
        request,
        "jobs/job_list.html",
        {
            "jobs": qs.order_by("-date_applied", "-created_at"),
            "q": q or "",
            "status": status_param or "",
            "status_choices": JobApplication.STATUS_CHOICES,
        },
    )


@login_required
def job_create_page(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = JobApplicationForm(request.POST, user=request.user)
        if form.is_valid():
            job = form.save(commit=False)
            job.user = request.user
            # Default follow-up date for UI display (not used by reminder endpoint yet)
            if not job.follow_up_date:
                job.follow_up_date = job.date_applied + timezone.timedelta(days=7)
            job.save()
            form.save_m2m()
            return redirect("job-list")
    else:
        form = JobApplicationForm(user=request.user)

    return render(request, "jobs/job_form.html", {"form": form, "title": "Add Job"})


@login_required
def job_edit_page(request: HttpRequest, job_id: int) -> HttpResponse:
    job = get_object_or_404(JobApplication, id=job_id, user=request.user)

    if request.method == "POST":
        form = JobApplicationForm(request.POST, instance=job, user=request.user)
        if form.is_valid():
            form.save()
            return redirect("job-list")
    else:
        form = JobApplicationForm(instance=job, user=request.user)

    return render(request, "jobs/job_form.html", {"form": form, "title": "Edit Job"})


@login_required
def job_delete_page(request: HttpRequest, job_id: int) -> HttpResponse:
    job = get_object_or_404(JobApplication, id=job_id, user=request.user)
    if request.method == "POST":
        job.delete()
        return redirect("job-list")
    return render(request, "jobs/job_delete.html", {"job": job})


@login_required
def resume_list_upload_page(request: HttpRequest) -> HttpResponse:
    if request.method == "POST":
        form = ResumeUploadForm(request.POST, request.FILES)
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()
            return redirect("resume-upload")
    else:
        form = ResumeUploadForm()

    resumes = Resume.objects.filter(user=request.user).order_by("-uploaded_at")
    return render(request, "resumes/resume_upload.html", {"form": form, "resumes": resumes})


