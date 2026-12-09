from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from .models import Resume, Education, WorkExperience, TEMPLATE_CONFIG
from .forms import ResumeForm, ResumeSkillsForm, EducationFormSet, WorkExperienceFormSet
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

@login_required
def create_resume(request):
    """Multi-page resume creation - Personal Info"""
    if request.method == 'POST':
        form = ResumeForm(request.POST)  # ← This should work now since ResumeForm only has personal fields
        if form.is_valid():
            resume = form.save(commit=False)
            resume.user = request.user
            resume.save()
            return redirect('resume_builder:resume_education', resume_id=resume.id)
    else:
        form = ResumeForm()
    
    return render(request, 'resume_builder/create_personal.html', {'form': form})

@login_required
def resume_education(request, resume_id):
    """Education page with dynamic forms"""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    
    if request.method == 'POST':
        formset = EducationFormSet(request.POST, instance=resume)
        if formset.is_valid():
            formset.save()
            return redirect('resume_builder:resume_experience', resume_id=resume.id)
    else:
        formset = EducationFormSet(instance=resume)
    
    return render(request, 'resume_builder/create_education.html', {
        'formset': formset,
        'resume': resume
    })

@login_required
def resume_experience(request, resume_id):
    """Work experience page with dynamic forms"""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    
    if request.method == 'POST':
        formset = WorkExperienceFormSet(request.POST, instance=resume)
        if formset.is_valid():
            formset.save()
            return redirect('resume_builder:resume_skills', resume_id=resume.id)
    else:
        formset = WorkExperienceFormSet(instance=resume)
    
    return render(request, 'resume_builder/create_experience.html', {
        'formset': formset,
        'resume': resume
    })

@login_required
def resume_skills(request, resume_id):
    """Skills, projects, certifications page"""
    resume = get_object_or_404(Resume, id=resume_id, user=request.user)
    
    if request.method == 'POST':
        form = ResumeSkillsForm(request.POST, instance=resume)  # ← Use skills form
        if form.is_valid():
            form.save()
            return redirect('resume_builder:resume_view', pk=resume.id)
    else:
        form = ResumeSkillsForm(instance=resume)  # ← Use skills form
    
    return render(request, 'resume_builder/create_skills.html', {
        'form': form,
        'resume': resume
    })

# Keep the rest of your views the same
@login_required
def resume_list(request):
    resumes = Resume.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'resume_builder/list.html', {'resumes': resumes})

@login_required
def resume_view(request, pk):
    resume = get_object_or_404(Resume, id=pk)

    return render(request, 'resume_builder/view.html', {
        'resume': resume,
        'template_config': TEMPLATE_CONFIG
    })

@login_required
def edit_resume(request, pk):
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    return redirect('resume_builder:resume_education', resume_id=resume.id)

@login_required
@require_POST
@csrf_exempt
def change_template(request, pk):
    """AJAX view to change resume template"""
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    new_template = request.POST.get('template')
    
    if new_template in dict(Resume.TEMPLATE_CHOICES):
        resume.template = new_template
        resume.save()
        return JsonResponse({
            'success': True, 
            'message': f'Template changed to {dict(Resume.TEMPLATE_CHOICES)[new_template]}',
            'template': new_template
        })
    
    return JsonResponse({'success': False, 'error': 'Invalid template'})

@login_required
def delete_resume(request, pk):
    """Delete a resume"""
    resume = get_object_or_404(Resume, pk=pk, user=request.user)
    if request.method == 'POST':
        resume.delete()
        return redirect('resume_builder:resume_list')
    return redirect('resume_builder:resume_list')