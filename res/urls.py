from django.urls import path
from .views import resume_builder

urlpatterns = [
    path('',resume_builder),
    path('generate_resume', resume_builder, name='resume_builder'),
]
