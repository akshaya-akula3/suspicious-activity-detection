from django import forms
from .models import SuspiciousActivity

class VideoUploadForm(forms.Form):
    video_file = forms.FileField(
        label='Upload Video',
        help_text='Supported formats: MP4, AVI, MOV, FLV',
        widget=forms.FileInput(attrs={'accept': 'video/*', 'class': 'form-control'})
    )
    description = forms.CharField(
        label='Description (Optional)',
        required=False,
        widget=forms.Textarea(attrs={'rows': 3, 'class': 'form-control'})
    )
    detected_by = forms.CharField(
        label='Camera/Location Name (Optional)',
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Front Door Camera'})
    )