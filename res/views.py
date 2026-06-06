from django.shortcuts import render, redirect
from django.contrib import messages
import pdfkit
from django.template.loader import render_to_string
from django.http import HttpResponse
import os
from django.conf import settings  # Import settings to get MEDIA_URL

def resume_builder(request):
    if request.method == 'POST':
        # Collect form data
        personal_info = {
            'name': request.POST.get('name'),
            'linkedin': request.POST.get('linkedin'),
            'phone': request.POST.get('phone'),
            'email': request.POST.get('email'),
            'location': request.POST.get('location'),
        }

        work_experience = []
        for i in range(len(request.POST.getlist('work_role'))):
            work_experience.append({
                'position': request.POST.getlist('work_role')[i],
                'company': request.POST.getlist('work_company')[i],
                'duration': request.POST.getlist('work_period')[i],
                'description': request.POST.getlist('work_responsibilities')[i],
            })

        projects = []
        for i in range(len(request.POST.getlist('project_title'))):
            projects.append({
                'name': request.POST.getlist('project_title')[i],
                'description': request.POST.getlist('project_description')[i],
            })

        education = []
        for i in range(len(request.POST.getlist('edu_degree'))):
            education.append({
                'degree': request.POST.getlist('edu_degree')[i],
                'institution': request.POST.getlist('edu_institution')[i],
                'duration': request.POST.getlist('edu_period')[i],
                'description': request.POST.getlist('edu_details')[i],
            })

        skills = {
            'technical': request.POST.getlist('skills_technical'),
            'languages': request.POST.getlist('skills_languages'),
        }

        interests = request.POST.getlist('interests')[0].split(', ')

        # Prepare data to pass to the template
        resume_data = {
            'personal_info': personal_info,
            'work_experience': work_experience,
            'projects': projects,
            'education': education,
            'skills_technical': skills['technical'],
            'skills_languages': skills['languages'],
            'interests': interests,
        }

        # Get the selected template type from the form
        template_type = request.POST.get('template_type', 'resume_template1')

        # Render the selected template with the collected data
        html = render_to_string(f'resume_{template_type}.html', {'resume': resume_data})

        # Generate PDF from the HTML string using pdfkit
        pdf_filename = f'{personal_info["name"]}_resume.pdf'
        pdf_filepath = os.path.join(settings.MEDIA_ROOT, 'resumes', pdf_filename)

        # Create the directory if it doesn't exist
        os.makedirs(os.path.dirname(pdf_filepath), exist_ok=True)

        # Save the PDF file
        pdfkit.from_string(html, pdf_filepath)

        # Add a success message for the user
        messages.success(request, 'Your resume has been successfully generated!',extra_tags='log')

        # Serve a page with JavaScript that triggers the download and redirects
        download_url = request.build_absolute_uri(f'{settings.MEDIA_URL}resumes/{pdf_filename}')
        usertype = request.user.usertype  # Adjust based on how you access user type
        if usertype == 3:
            redirect_url = 'student_dashboard'
        elif usertype == 2:
            redirect_url = 'alumni_dashboard'
        else:
            redirect_url = 'generate_resume'  # Set a default or error dashboard if needed

        return render(request, 'download_and_redirect.html', {'download_url': download_url, 'redirect_url': redirect_url})

    return render(request, 'form.html')
