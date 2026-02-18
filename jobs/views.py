from datetime import timedelta

from django.db.models import Count
from django.utils import timezone
from django.core.mail import send_mail
from rest_framework import generics, permissions, viewsets, filters, status
from rest_framework.response import Response
from rest_framework.decorators import action

from .models import JobApplication, Resume
from .serializers import (
    UserRegisterSerializer,
    JobApplicationSerializer,
    ResumeSerializer,
)


class RegisterView(generics.CreateAPIView):
    """
    Simple user registration endpoint.
    """

    permission_classes = [permissions.AllowAny]
    serializer_class = UserRegisterSerializer


class ResumeViewSet(viewsets.ModelViewSet):
    """
    Upload and manage resumes.
    """

    serializer_class = ResumeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Resume.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class JobApplicationViewSet(viewsets.ModelViewSet):
    """
    CRUD, search and filter for job applications.
    """

    serializer_class = JobApplicationSerializer
    permission_classes = [permissions.IsAuthenticated]
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["company_name", "role"]
    ordering_fields = ["date_applied", "status", "created_at"]

    def get_queryset(self):
        queryset = JobApplication.objects.filter(user=self.request.user)
        status_param = self.request.query_params.get("status")
        if status_param:
            queryset = queryset.filter(status=status_param)
        return queryset

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class DashboardSummaryView(generics.GenericAPIView):
    """
    Returns:
    - total applications
    - total interviews
    - total offers
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        qs = JobApplication.objects.filter(user=request.user)
        total_jobs = qs.count()
        interviews = qs.filter(status=JobApplication.STATUS_INTERVIEW).count()
        offers = qs.filter(status=JobApplication.STATUS_OFFER).count()
        data = {
            "total_jobs": total_jobs,
            "interviews": interviews,
            "offers": offers,
        }
        return Response(data)


class MonthlyApplicationsView(generics.GenericAPIView):
    """
    Returns a small dataset suitable for a monthly applications graph.
    """

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, *args, **kwargs):
        qs = (
            JobApplication.objects.filter(user=request.user)
            .values("date_applied__year", "date_applied__month")
            .annotate(count=Count("id"))
            .order_by("date_applied__year", "date_applied__month")
        )
        data = [
            {
                "year": row["date_applied__year"],
                "month": row["date_applied__month"],
                "count": row["count"],
            }
            for row in qs
        ]
        return Response(data)


class SendRemindersView(generics.GenericAPIView):
    """
    Trigger email reminders:
    - Interview reminders where interview date is within the next 2 days.
    - Follow-up reminders 7 days after application where status is still applied.
    """

    permission_classes = [permissions.IsAuthenticated]

    def post(self, request, *args, **kwargs):
        user = request.user
        today = timezone.now().date()

        # Interview reminders: interview in next 2 days
        upcoming_interviews = JobApplication.objects.filter(
            user=user,
            status=JobApplication.STATUS_INTERVIEW,
            interview_date__gte=today,
            interview_date__lte=today + timedelta(days=2),
        )

        # Follow-up reminders: 7 days after applied, still in applied state
        followups = JobApplication.objects.filter(
            user=user,
            status=JobApplication.STATUS_APPLIED,
            date_applied=today - timedelta(days=7),
        )

        sent = 0

        for application in upcoming_interviews:
            subject = f"Interview reminder: {application.company_name} - {application.role}"
            message = (
                f"Hi {user.username},\n\n"
                f"You have an upcoming interview with {application.company_name} "
                f"for the {application.role} role on {application.interview_date}.\n\n"
                "Good luck!"
            )
            send_mail(subject, message, None, [user.email])
            sent += 1

        for application in followups:
            subject = f"Follow-up reminder: {application.company_name} - {application.role}"
            message = (
                f"Hi {user.username},\n\n"
                f"It's been 7 days since you applied to {application.company_name} "
                f"for the {application.role} role (applied on {application.date_applied}).\n"
                "Consider sending a polite follow-up email.\n"
            )
            send_mail(subject, message, None, [user.email])
            sent += 1

        return Response({"reminders_sent": sent}, status=status.HTTP_200_OK)


# Create your views here.
