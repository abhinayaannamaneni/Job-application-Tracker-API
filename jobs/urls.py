from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token

from . import views

router = DefaultRouter()
router.register("jobs", views.JobApplicationViewSet, basename="job")
router.register("resumes", views.ResumeViewSet, basename="resume")

urlpatterns = [
    # Auth
    path("auth/register/", views.RegisterView.as_view(), name="register"),
    path("auth/login/", obtain_auth_token, name="login"),
    # Dashboard
    path("dashboard/summary/", views.DashboardSummaryView.as_view(), name="dashboard-summary"),
    path("dashboard/monthly/", views.MonthlyApplicationsView.as_view(), name="dashboard-monthly"),
    # Reminders
    path(
        "reminders/send/",
        views.SendRemindersView.as_view(),
        name="send-reminders",
    ),
    # Routers (jobs, resumes)
    path("", include(router.urls)),
]


