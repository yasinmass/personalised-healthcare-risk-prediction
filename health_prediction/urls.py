from django.urls import path
from .views import PredictionView, PredictionHistoryView, dashboard

urlpatterns = [
    path('api/predict/', PredictionView.as_view(), name='predict'),
    path('api/history/', PredictionHistoryView.as_view(), name='history'),
    path('', dashboard, name='dashboard'),
]
