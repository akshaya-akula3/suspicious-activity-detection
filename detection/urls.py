from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload_video, name='upload_video'),
    path('result/<int:activity_id>/', views.detection_result, name='detection_result'),
    path('dashboard/', views.dashboard, name='dashboard'),
]