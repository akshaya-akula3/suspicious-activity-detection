from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import JsonResponse
from .forms import VideoUploadForm
from .models import SuspiciousActivity
from detection.ml.inference import predict_activity
from .notifications import NotificationManager
import os
from django.conf import settings

def home(request):
    return render(request, 'detection/home.html')

def upload_video(request):
    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video_file = request.FILES['video_file']
            description = form.cleaned_data.get('description', '')
            detected_by = form.cleaned_data.get('detected_by', 'Unknown Camera')
            
            # Create a new activity record
            activity = SuspiciousActivity.objects.create(
                video_file=video_file,
                description=description,
                detected_by=detected_by,
                status='pending'
            )
            
            # Run detection on the video
            try:
                video_path = activity.video_file.path
                label, confidence = predict_activity(video_path)
                is_suspicious = label != "Normal"
                activity.description = label
                # Update activity with detection results
                activity.confidence_score = confidence
                
                if is_suspicious:
                    activity.status = 'confirmed'
                    activity.save()
                    
                    # Send notifications
                    NotificationManager.notify(activity)
                    
                    messages.success(request, f'Suspicious activity detected! Confidence: {confidence:.2f}%')
                else:
                    activity.status = 'false_alarm'
                    activity.save()
                    messages.info(request, f'No suspicious activity detected. Confidence: {confidence:.2f}%')
            
            except Exception as e:
                messages.warning(request, f'Detection completed but with issues: {str(e)}')
                activity.status = 'pending'
                activity.save()
            
            return redirect('detection_result', activity_id=activity.id)
        else:
            messages.error(request, 'Error uploading video. Please try again.')
    else:
        form = VideoUploadForm()
    
    return render(request, 'detection/upload.html', {'form': form})

def detection_result(request, activity_id):
    try:
        activity = SuspiciousActivity.objects.get(id=activity_id)
    except SuspiciousActivity.DoesNotExist:
        messages.error(request, 'Activity not found.')
        return redirect('upload_video')
    
    return render(request, 'detection/result.html', {'activity': activity})

def dashboard(request):
    activities = SuspiciousActivity.objects.all()[:20]  # Last 20 activities
    context = {
        'total_activities': SuspiciousActivity.objects.count(),
        'confirmed_activities': SuspiciousActivity.objects.filter(status='confirmed').count(),
        'pending_activities': SuspiciousActivity.objects.filter(status='pending').count(),
        'activities': activities
    }
    return render(request, 'detection/dashboard.html', context)