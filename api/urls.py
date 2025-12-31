from django.urls import path
from .views import HealthView

urlpatterns = [
    path("v1/health/", HealthView.as_view()),
        path('health/', views.HealthView.as_view(), name='health'),
    path('encrypt/', views.EncryptView.as_view(), name='encrypt'),
    path('decrypt/', views.DecryptView.as_view(), name='decrypt'),
    path('batch-encrypt/', views.BatchEncryptView.as_view(), name='batch-encrypt'),
    path('info/', views.CipherInfoView.as_view(), name='cipher-info'),
]
