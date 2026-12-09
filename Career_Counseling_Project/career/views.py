import os
import re
from django.core.exceptions import ValidationError
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib.auth import update_session_auth_hash
from django.db import transaction
from allauth.account.forms import LoginForm as AllauthLoginForm
from allauth.account.views import LoginView
from .forms import ProfileUpdateForm
from .forms import (
    CustomUserCreationForm,
    LoginForm as CustomLoginForm,
    ProfileForm,
    CustomPasswordChangeForm
)

from django.contrib.auth.forms import PasswordChangeForm
from .models import DomainQuestion, InterestQuestion
import random

from .models import InterestQuestion
from collections import Counter
from .models import InterestResult
from career.models import Domain
from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
import json
import requests
from django.http import JsonResponse
from .models import DomainQuestion  # ✅ Actual model name
from .models import InterestResult, Domain
import joblib
import numpy as np
import json
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import InterestQuestion, InterestOption, InterestResult, Domain
# Load trained ML model once (global)
ml_model = joblib.load("interest_model.pkl")  # adjust path if needed

CustomUser = get_user_model()

# -------------------------
# Custom Password Validator
# -------------------------
def validate_password(password):
    errors = []
    if len(password) < 8:
        errors.append('Password must be at least 8 characters long.')
    if not re.search(r'[A-Z]', password):
        errors.append('Password must contain at least one uppercase letter.')
    if not re.search(r'[0-9]', password):
        errors.append('Password must contain at least one number.')
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append('Password must contain at least one special character.')
    if errors:
        raise ValidationError(errors)
    return password

# -------------------------
# Signup View
# -------------------------
from django.contrib.auth import login
from django.contrib import messages
from django.db import transaction

@transaction.atomic
def signup_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            # Save the user object and get the user instance
            user = form.save()

            # Explicitly set the backend for the login
            login(request, user, backend='django.contrib.auth.backends.ModelBackend')

            messages.success(request, 'Signup successful. You are now logged in.')
            return redirect('dashboard')  # Redirect to the desired page after login

    else:
        form = CustomUserCreationForm()

    return render(request, 'signup.html', {'form': form})

# -------------------------
# Login View
# -------------------------
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.warning(request, '⚠️ Invalid username or password.')
            return render(request, 'login.html', {'form': CustomLoginForm()})

    return render(request, 'login.html', {'form': CustomLoginForm()})

# -------------------------
# Logout View
# -------------------------
def logout_view(request):
    logout(request)
    return redirect('login')

# -------------------------
# Terms View
# -------------------------
def terms_view(request):
    return render(request, 'terms.html')

# -------------------------
# Dashboard View
# -------------------------
@login_required
def dashboard_view(request):
    return render(request, 'dashboard.html')

# -------------------------
# Profile View
# -------------------------

@login_required
def profile_view(request):
    user = request.user
    user_profile = user.userprofile

    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=user)

        if form.is_valid():
            user = form.save(commit=False)  # ⬅️ Don't save to DB yet

            # Graduation Stream logic
            graduation_stream = request.POST.get('graduation_stream')
            other_stream = request.POST.get('other_graduation_stream')

            if graduation_stream == "Other" and other_stream:
                user.graduation_stream = other_stream
                user_profile.other_graduation_stream = other_stream
            else:
                user.graduation_stream = graduation_stream
                user_profile.other_graduation_stream = ''

            user.save()
            user_profile.save()

            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')
        else:
            messages.error(request, 'There were errors in your form. Please check below.')
    else:
        form = ProfileForm(instance=user)

    context = {
        'form': form,
        'user_profile': user_profile,
        'graduation_stream': user.graduation_stream,
        'other_graduation_stream': user_profile.other_graduation_stream,
    }
    return render(request, 'profile.html', context)

# -------------------------
# Section Views (Dynamic Rendering)
# -------------------------
allowed_sections = {'domains', 'assessment', 'result', 'roadmap', 'courses', 'progress'}

def render_section(section_name):
    @login_required
    def view(request):
        if section_name not in allowed_sections:
            return redirect('dashboard')
        return render(request, f'{section_name}.html')
    return view


# Assign dynamic views for sections
domains_view = render_section('domains')
assessment_view = render_section('assessment')
result_view = render_section('result')

@login_required
def interest_result_page(request):
    top_domains = request.session.get('top_domains', [])
    return render(request, 'interest_result.html', {'top_domains': top_domains})




from .models import DomainTestResult, Roadmap
from django.contrib import messages
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
import re

@login_required
def roadmap_view(request, domain_id=None):
    user = request.user

    if domain_id:
        try:
            test_result = DomainTestResult.objects.get(user=user, domain__DomainID=domain_id)
        except DomainTestResult.DoesNotExist:
            messages.error(request, "No test result for selected domain.")
            return redirect('domain_result_history')

        domain = test_result.domain
        score = test_result.score

        # Determine roadmap level
        if score < 40:
            level = "beginner"
        elif 40 <= score <= 60:
            level = "intermediate"
        else:
            if user.tenth_percentage and user.twelfth_percentage:
                if user.tenth_percentage >= 60 and user.twelfth_percentage >= 60:
                    level = "expert"
                else:
                    level = "intermediate"
            else:
                level = "intermediate"

        # Save/update roadmap
        roadmap, created = Roadmap.objects.update_or_create(
            user=user,
            defaults={"domain": domain, "level": level}
        )
        domain_folder = re.sub(r'[\s/]+', '_', domain.DomainName)

        # Always render the **single roadmap.html**
        return render(request, "roadmap.html", {
            "domain_name": domain.DomainName,
            "domain_folder": domain_folder,
            "level": level
        })

    else:
        # If no domain_id, load existing roadmap
        try:
            roadmap = Roadmap.objects.get(user=user)
            # Always load single combined roadmap.html
            domain_folder = re.sub(r'[\s/]+', '_', roadmap.domain.DomainName)

            return render(request, "roadmap.html", {
                "domain_name": roadmap.domain.DomainName,
                "domain_folder": domain_folder,
                "level": roadmap.level
            })
        except Roadmap.DoesNotExist:
            return redirect("domain_result_history")
        
from django.shortcuts import render
from .models import Domain
from django.contrib.auth.decorators import login_required

@login_required
def courses_view(request):
    # Fetch all domains to populate dropdown
    domains_qs = Domain.objects.all().order_by('DomainName')
    domains = {d.DomainName: [] for d in domains_qs}

    return render(request, 'courses.html', {'domains': domains})



# views.py
from django.contrib.auth.decorators import login_required
from django.shortcuts import render
from .models import UserProfile

@login_required
def progress_view(request):
    profile = UserProfile.objects.get(user=request.user)

    roadmap_done = Roadmap.objects.filter(user=request.user).exists()
    domain_test_done = DomainTestResult.objects.filter(user=request.user).exists()

    context = {
        "profile_complete": profile.is_complete(),
        "test_done": request.user.interestresult_set.exists(),
        "roadmap_done": roadmap_done,
        "domain_test_done": domain_test_done,
    }
    return render(request, "progress.html", context)


# -------------------------
# Default Home Redirect
# -------------------------
def home_view(request):
    return redirect('login')


 
# -------------------------
# test_view
# -------------------------




from django.shortcuts import render, get_object_or_404
from .models import Domain, DomainQuestion
@login_required
def start_test(request, domain_id):
    domain = get_object_or_404(Domain, DomainID=domain_id)

    if 'domain_test_questions' in request.session and request.session.get('domain_test_domain') == domain_id:
        # Reuse questions if already stored for this domain
        question_ids = request.session['domain_test_questions']
        questions = list(DomainQuestion.objects.filter(DomainQuestionID__in=question_ids))
    else:
        # Randomize and store in session
        all_questions = DomainQuestion.objects.filter(Domain=domain)
        questions = random.sample(list(all_questions), min(50, len(all_questions)))

        request.session['domain_test_questions'] = [q.DomainQuestionID for q in questions]
        request.session['domain_test_domain'] = domain_id
        request.session.modified = True

    return render(request, 'domain_test.html', {
        'domain': domain,
        'questions': questions,
    })

from django.db.models import Case, When
@csrf_exempt
@login_required
def submit_test(request, domain_id):
    domain = get_object_or_404(Domain, DomainID=domain_id)
    question_ids = request.session.get('domain_test_questions', [])
    questions = DomainQuestion.objects.filter(DomainQuestionID__in=question_ids).order_by(
    Case(*[When(DomainQuestionID=pk, then=pos) for pos, pk in enumerate(question_ids)])
)
    try:
        user_answers = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"status": "error", "message": "Invalid JSON"}, status=400)

    graded = []
    score = 0

    for question in questions:
        qid = str(question.DomainQuestionID)
        selected = user_answers.get(qid)
        correct = question.CorrectAnswer

        is_correct = (selected == correct)
        if is_correct:
            score += 2

        graded.append({
            "id": qid,
            "text": question.QuestionText,
            "options": {
                "A": question.OptionA,
                "B": question.OptionB,
                "C": question.OptionC,
                "D": question.OptionD,
         },
         "selected": selected,
         "correct": correct,
         "explanation": question.Explanation,
         "is_correct": is_correct,
         })


    # ✅ DELETE existing result if any
    from .models import DomainTestResult
    DomainTestResult.objects.filter(user=request.user, domain=domain).delete()

    # ✅ Save new result
    DomainTestResult.objects.create(
        user=request.user,
        domain=domain,
        score=score
    )

    request.session['graded_result'] = graded
    request.session['domain_test_score'] = score
    request.session['domain_test_domain'] = domain_id

    return JsonResponse({
        "status": "success",
        "redirect_url": f"/domain-result/{domain_id}/"
    })


@login_required
def domain_result_view(request, domain_id):
    domain = get_object_or_404(Domain, DomainID=domain_id)
    graded = request.session.get('graded_result', [])
    score = request.session.get('domain_test_score', 0)

    return render(request, 'domain_result.html', {
        'domain': domain,
        'score': score,
        'graded': graded,
    })


from django.db.models import Prefetch
from .models import InterestQuestion, InterestOption

@login_required
def interest_questions_view(request):
    # Random 25 questions, prefetched options
    questions = (InterestQuestion.objects
                 .order_by('?')
                 .prefetch_related(Prefetch('options', queryset=InterestOption.objects.all()))
                 [:25])
    return render(request, 'interest_questions.html', {'questions': questions})




@csrf_exempt
@login_required
def save_interest_answer(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            q_id = data.get("question_id")
            answer = data.get("answer")

            # Save logic here - example:
            # question = InterestQuestion.objects.get(id=q_id)
            # response = InterestAnswer.objects.update_or_create(user=request.user, question=question, defaults={"answer": answer})

            return JsonResponse({"status": "success"})
        except Exception as e:
            return JsonResponse({"status": "error", "message": str(e)})
    return JsonResponse({"status": "error", "message": "Invalid request"})
@csrf_exempt
@login_required
def submit_interest_test(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "Invalid request method"}, status=405)

    # Prevent multiple submissions
    if InterestResult.objects.filter(user=request.user).exists():
        # ✅ Allow redirect to result page instead of blocking
        return JsonResponse({
            "status": "error",
            "message": "You have already taken the Interest Test.",
            "redirect_url": "/interest-result/"
        }, status=403)


    try:
        data = json.loads(request.body)
        answers = data.get("answers", {})  # {question_id: option_label}

        # Convert answers to numeric format for ML model
        answer_vector = []
        for qid in range(1, 26):  # assuming 25 questions
            label = answers.get(str(qid), "A").upper()
            numeric = ord(label) - ord('A')  # A=0, B=1, C=2, D=3
            answer_vector.append(numeric)

        input_array = np.array(answer_vector).reshape(1, -1)

        # Predict probabilities for all domains
        probabilities = ml_model.predict_proba(input_array)[0]  # shape: (num_domains,)
        # Get top 3 domains (or adjust number as needed)
        top_indices = np.argsort(probabilities)[::-1][:3]  # descending order
        top_domain_ids = top_indices.tolist()

        # Save all recommended domains
        InterestResult.objects.create(
            user=request.user,
            recommended_domains=top_domain_ids
        )

        # Store in session for immediate display
        request.session['user_answers'] = answers
        request.session['top_domains'] = top_domain_ids

        return JsonResponse({"status": "success", "redirect_url": "/interest-result/"})

    except Exception as e:
        return JsonResponse({"status": "error", "message": str(e)}, status=400)

from .models import DomainTestResult

@login_required
def domain_result_history_view(request):
    results = DomainTestResult.objects.filter(user=request.user).select_related('domain').order_by('-submitted_at')
    return render(request, 'domain_result_history.html', {'results': results})




@login_required
def interest_result_view(request):
    try:
        result = InterestResult.objects.get(user=request.user)
        top_domain_ids = list(map(int, result.recommended_domains))
    except InterestResult.DoesNotExist:
        return redirect("interest_questions")  # if no result, redirect

    domains = Domain.objects.filter(DomainID__in=top_domain_ids)

    # Optional: add icon files
    domain_icon_map = {
        "UI/UX Design": "uiux.png",
        "VLSI/Chip Design": "vlsi.png",
        "AR/VR Development": "arvr.png",
    }
    for d in domains:
        d.icon_file = domain_icon_map.get(d.DomainName, f"{d.DomainName}.png")

    return render(request, "interest_result.html", {"domains": domains})

    
@login_required
def domain_test_view(request, domain_id):
    domain = get_object_or_404(Domain, DomainID=domain_id)

    # Any additional logic to fetch questions related to the domain, if needed
    return render(request, 'domain_test.html', {'domain': domain})


@login_required
def domain_list_view(request):
    domains = Domain.objects.all()

    # Special mappings for icons
    domain_icon_map = {
        "UI/UX Design": "uiux.png",
        "VLSI/Chip Design": "vlsi.png",
        "AR/VR Development": "arvr.png",
        # others will fallback
    }

    # Attach icon file to each domain object
    for d in domains:
        d.icon_file = domain_icon_map.get(d.DomainName, f"{d.DomainName}.png")

    return render(request, 'domain_list.html', {'domains': domains})


from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Progress
import json

@login_required
def progress_view(request):
    progress, _ = Progress.objects.get_or_create(user=request.user)

    done_count = sum([
        progress.profile_complete,
        progress.test_complete,
        progress.roadmap_complete,
        progress.courses_complete,
        progress.domain_complete,
    ])

    context = {
        'progress': progress,
        'done_count': done_count
    }
    return render(request, 'progress.html', context)

@csrf_exempt
@login_required
def update_progress_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        task = data.get('task')
        progress, _ = Progress.objects.get_or_create(user=request.user)

        if task == 'profile':
            progress.profile_complete = True
        elif task == 'test':
            progress.test_complete = True
        elif task == 'roadmap':
            progress.roadmap_complete = True
        elif task == 'courses':
            progress.courses_complete = True
        progress.save()
        return JsonResponse({'status': 'success'})
    return JsonResponse({'status': 'error'}, status=400)

from django.views.decorators.csrf import csrf_exempt
from django.http import JsonResponse

@login_required
@csrf_exempt
def reset_progress_view(request):
    if request.method == "POST":
        progress, _ = Progress.objects.get_or_create(user=request.user)
        progress.profile_complete = False
        progress.test_complete = False
        progress.roadmap_complete = False
        progress.courses_complete = False
        progress.domain_complete = False
        progress.save()
        return JsonResponse({'status': 'reset'})
    return JsonResponse({'error': 'Invalid request'}, status=400)

# @login_required
# def jobs_page_view(request):
#     """
#     Renders the main jobs page.
#     The initial search domain is passed via a URL parameter.
#     """
#     initial_domain = request.GET.get('domain', '')
#     return render(request, 'jobs.html', {'initial_domain': initial_domain})

# In career/views.py

@login_required
def jobs_page_view(request):
    """
    Renders the main jobs page with added debugging.
    """
    print("--- DEBUGGING jobs_page_view ---")
    print(f"Attempting to find results for user: {request.user.username} (ID: {request.user.id})")

    domain_query = request.GET.get('domain', None)
    
    if domain_query:
        initial_domains = [domain_query]
        print(f"Found single domain from URL: {initial_domains}")
    else:
        try:
            # Try to get the result for the currently logged-in user
            result = InterestResult.objects.get(user=request.user)
            print(f"SUCCESS: Found InterestResult for user ID: {result.user.id}")
            domain_ids = result.recommended_domains
            initial_domains = list(Domain.objects.filter(DomainID__in=domain_ids).values_list('DomainName', flat=True))
            print(f"Recommended domains found: {initial_domains}")
        except InterestResult.DoesNotExist:
            initial_domains = []
            print("ERROR: InterestResult.DoesNotExist was raised. No record found for this user.")
        except Exception as e:
            initial_domains = []
            print(f"An unexpected error occurred: {e}")

    print("---------------------------------")
    return render(request, 'jobs.html', {'initial_domains_json': json.dumps(initial_domains)})

# In career/views.py

# In career/views.py

@login_required
def jobs_api_view(request):
    """
    Fetches jobs from SerpApi, adding the job type to the main query for better accuracy.
    """
    domain_queries = request.GET.get('domains', '').split(',')
    location = request.GET.get('location', 'India')
    employment_type = request.GET.get('employment_type', '')

    if not domain_queries or domain_queries == ['']:
        return JsonResponse({"error": "A domain query is required."}, status=400)

    all_jobs = []
    for domain in domain_queries:
        if not domain: continue

        # --- MODIFIED QUERY LOGIC ---
        # Start with the base domain query
        query_parts = [domain]
        
        # Add a more descriptive job type to the query string if selected
        if employment_type == 'INTERN':
            query_parts.append("internship")
        
        # Add the location to the query
        query_parts.append(f"in {location}")
        
        # Join all parts into the final query string
        final_query = " ".join(query_parts)
        # --- END MODIFIED LOGIC ---

        params = {
            "engine": "google_jobs",
            "q": final_query, # Use the new, more specific query
            "api_key": os.getenv("SERPAPI_API_KEY", ""),
            "gl": "in",
            "hl": "en",
        }
        
        # We still include the formal employment_type parameter for good measure
        if employment_type:
            params['employment_type'] = employment_type

        try:
            response = requests.get("https://serpapi.com/search.json", params=params)
            response.raise_for_status()
            jobs = response.json().get('jobs_results', [])
            all_jobs.extend(jobs)
        except requests.exceptions.RequestException as e:
            print(f"Error fetching jobs for {domain}: {e}")

    random.shuffle(all_jobs)
    return JsonResponse(all_jobs, safe=False)

from django.http import JsonResponse
import requests

def search_courses(request):
    query = request.GET.get('q', '')
    domain = request.GET.get('domain', '')

    # Example: fetch from Udemy API or a JSON dataset
    # For now, use static sample to test dynamic rendering
    sample_courses = [
        {"title": f"{domain} Course 1", "link": "https://example.com/1", "description": f"Learn {domain} basics", "image": ""},
        {"title": f"{domain} Course 2", "link": "https://example.com/2", "description": f"{domain} advanced topics", "image": ""},
        {"title": f"{domain} Course 3", "link": "https://example.com/3", "description": f"Master {domain}", "image": ""},
    ]
    filtered_courses = [c for c in sample_courses if query.lower() in c['title'].lower()]

    return JsonResponse({"courses": filtered_courses[:4]})
