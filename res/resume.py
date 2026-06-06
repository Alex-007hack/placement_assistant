from django.shortcuts import render
from django.http import HttpResponse
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle


def resume_builder(request):
    if request.method == 'POST':
        personal_info = {
            'name': request.POST.get('name'),
            'linkedin': request.POST.get('linkedin'),
            'phone': request.POST.get('phone'),
            'email': request.POST.get('email'),
            'location': request.POST.get('location'),
        }

        # Collect work experience
        work_experience = []
        for i in range(len(request.POST.getlist('work_role'))):
            work_experience.append({
                'role': request.POST.getlist('work_role')[i],
                'company': request.POST.getlist('work_company')[i],
                'period': request.POST.getlist('work_period')[i],
                'responsibilities': request.POST.getlist('work_responsibilities')[i].split(', '),
            })

        # Collect projects
        projects = []
        for i in range(len(request.POST.getlist('project_title'))):
            projects.append({
                'title': request.POST.getlist('project_title')[i],
                'description': request.POST.getlist('project_description')[i],
            })

        # Collect education
        education = []
        for i in range(len(request.POST.getlist('edu_degree'))):
            education.append({
                'degree': request.POST.getlist('edu_degree')[i],
                'institution': request.POST.getlist('edu_institution')[i],
                'period': request.POST.getlist('edu_period')[i],
                'details': request.POST.getlist('edu_details')[i],
            })
            print(education)

        skills = {
            'technical': request.POST.getlist('skills_technical'),
            'languages': request.POST.getlist('skills_languages'),
        }

        interests = request.POST.getlist('interests')[0].split(', ')

        # Get the selected template type
        template_type = request.POST.get('template_type', 'template1')

        # Call the create_pdf function
        create_pdf(personal_info, work_experience, projects, education, skills, interests, template_type)

        # Return the generated PDF
        with open("resume.pdf", "rb") as pdf:
            response = HttpResponse(pdf.read(), content_type='application/pdf')
            response['Content-Disposition'] = 'attachment; filename="resume.pdf"'
            return response

    return render(request, 'form.html')


def create_pdf(personal_info, work_experience, projects, education, skills, interests, template_type):
    doc = SimpleDocTemplate("resume.pdf", pagesize=A4)
    styles = getSampleStyleSheet()

    # Custom styles
    styles.add(ParagraphStyle(name='Name', fontSize=24, textColor='#2980B9', spaceAfter=5, leading=30, bold=True))
    styles.add(ParagraphStyle(name='ContactInfo', fontSize=10, textColor=colors.black, spaceAfter=5))
    styles.add(ParagraphStyle(name='SectionHeader', fontSize=14, textColor='#2980B9', spaceAfter=10, bold=True))
    styles.add(ParagraphStyle(name='Content', fontSize=10, textColor=colors.black, spaceAfter=3))
    styles.add(ParagraphStyle(name='SubHeader', fontSize=12, textColor=colors.black, bold=True))

    elements = []

    # Add personal information
    elements.append(Paragraph(personal_info['name'], styles['Name']))
    contact_info = f"LinkedIn: {personal_info['linkedin']} | Phone: {personal_info['phone']} | Email: {personal_info['email']}"
    elements.append(Paragraph(contact_info, styles['ContactInfo']))
    elements.append(Paragraph(personal_info['location'], styles['ContactInfo']))
    elements.append(Spacer(1, 12))

    # Section for template 1
    if template_type == 'template1':
        elements.append(Paragraph('WORK EXPERIENCE', styles['SectionHeader']))
        for work in work_experience:
            elements.append(Paragraph(f"{work['role']} at {work['company']}", styles['SubHeader']))
            elements.append(Paragraph(f"{work['period']}", styles['Content']))
            for responsibility in work['responsibilities']:
                elements.append(Paragraph(f"• {responsibility}", styles['Content']))
            elements.append(Spacer(1, 12))

        elements.append(Paragraph('PROJECTS', styles['SectionHeader']))
        for project in projects:
            elements.append(Paragraph(project['title'], styles['SubHeader']))
            elements.append(Paragraph(project['description'], styles['Content']))
            elements.append(Spacer(1, 12))

        elements.append(Paragraph('EDUCATION', styles['SectionHeader']))
        for edu in education:
            elements.append(Paragraph(f"{edu['degree']} - {edu['institution']}", styles['SubHeader']))
            elements.append(Paragraph(edu['period'], styles['Content']))
            elements.append(Paragraph(edu['details'], styles['Content']))
            elements.append(Spacer(1, 12))

    # Section for template 2 (more modern design)
    elif template_type == 'template2':
        # Add table for work experience
        elements.append(Paragraph('EXPERIENCE', styles['SectionHeader']))
        work_data = []
        for work in work_experience:
            work_data.append([Paragraph(f"{work['company']}", styles['SubHeader']), Paragraph(f"{work['role']}", styles['Content'])])
            work_data.append([Paragraph(f"{work['period']}", styles['Content']), Paragraph("Responsibilities:", styles['Content'])])
            for responsibility in work['responsibilities']:
                work_data.append(["", Paragraph(f"• {responsibility}", styles['Content'])])
        work_table = Table(work_data, colWidths=[100, 400])
        work_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#2980B9')),
        ]))
        elements.append(work_table)
        elements.append(Spacer(1, 12))

        elements.append(Paragraph('PROJECTS', styles['SectionHeader']))
        project_data = [[Paragraph(project['title'], styles['SubHeader']), Paragraph(project['description'], styles['Content'])] for project in projects]
        project_table = Table(project_data, colWidths=[100, 400])
        project_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#2980B9')),
        ]))
        elements.append(project_table)
        elements.append(Spacer(1, 12))

    # Add skills and interests
    elements.append(Paragraph('SKILLS', styles['SectionHeader']))
    elements.append(Paragraph('Technical: ' + ', '.join(skills['technical']), styles['Content']))
    elements.append(Paragraph('Languages: ' + ', '.join(skills['languages']), styles['Content']))
    elements.append(Spacer(1, 12))

    elements.append(Paragraph('INTERESTS', styles['SectionHeader']))
    elements.append(Paragraph(', '.join(interests), styles['Content']))

    # Build the document
    doc.build(elements)
