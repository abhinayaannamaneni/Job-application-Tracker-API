from django.urls import path

from . import web_views

urlpatterns = [
    path("", web_views.dashboard_page, name="dashboard"),
    path("login/", web_views.WebLoginView.as_view(), name="login"),
    path("logout/", web_views.WebLogoutView.as_view(), name="logout"),
    path("register/", web_views.register_page, name="register-page"),
    path("jobs/", web_views.job_list_page, name="job-list"),
    path("jobs/new/", web_views.job_create_page, name="job-create"),
    path("jobs/<int:job_id>/edit/", web_views.job_edit_page, name="job-edit"),
    path("jobs/<int:job_id>/delete/", web_views.job_delete_page, name="job-delete"),
    path("resumes/", web_views.resume_list_upload_page, name="resume-upload"),
]


