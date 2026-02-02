"""
URL configuration for equipment API.
"""
from django.urls import path
from .views import HealthView, LoginView, GuestLoginView, GoogleLoginView, UploadView, SummaryView, HistoryView, ReportView

urlpatterns = [
    path('health/', HealthView.as_view(), name='health'),
    path('auth/login/', LoginView.as_view(), name='login'),
    path('auth/guest/', GuestLoginView.as_view(), name='guest'),
    path('auth/google/', GoogleLoginView.as_view(), name='google'),
    path('upload/', UploadView.as_view(), name='upload'),
    path('summary/', SummaryView.as_view(), name='summary'),
    path('history/', HistoryView.as_view(), name='history'),
    path('report/', ReportView.as_view(), name='report'),
]
