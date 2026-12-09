import json, os
from django.http import JsonResponse
from django.shortcuts import render
from django.views.decorators.csrf import csrf_exempt
from django.conf import settings
from dotenv import load_dotenv
from django.contrib.auth.decorators import login_required
from .models import ChatMessage
import google.generativeai as genai

load_dotenv()
API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=API_KEY)

# Load career data
CAREER_FILE = os.path.join(settings.BASE_DIR, "chatbot", "careers.json")
with open(CAREER_FILE) as f:
    career_data = json.load(f)

@login_required
def chatbot_page(request):
    return render(request, 'chatbot/chatbot_page.html')

@login_required
def get_messages(request):
    """Return all previous chat messages for the logged-in user"""
    messages = ChatMessage.objects.filter(user=request.user).order_by("timestamp")
    data = [{"sender": m.sender, "text": m.message} for m in messages]
    return JsonResponse({"messages": data})

@csrf_exempt
@login_required
def new_chat(request):
    """Clear all previous messages for the current user"""
    if request.method == "POST":
        ChatMessage.objects.filter(user=request.user).delete()
        return JsonResponse({"status": "ok"})
    return JsonResponse({"error": "POST only"}, status=400)

@csrf_exempt
@login_required
def chat(request):
    """Handle a new user message, generate bot reply, and store both"""
    if request.method != "POST":
        return JsonResponse({"error": "POST only"}, status=400)

    data = json.loads(request.body)
    user_message = data.get("message", "").strip()
    if not user_message:
        return JsonResponse({"reply": "Please enter a message."})

    # Save user message to DB
    ChatMessage.objects.create(user=request.user, sender="user", message=user_message)

    # Find career context if any
    context = ""
    for key, info in career_data.items():
        if key in user_message.lower():
            context = info
            break

    # Build conversation history for prompt
    history_qs = ChatMessage.objects.filter(user=request.user).order_by("timestamp")
    history_text = "\n".join(
        f"{m.sender.capitalize()}: {m.message}" for m in history_qs
    )

    prompt = f"""
    You are a helpful career counseling assistant.
    Here is the conversation so far:
    {history_text}

    Additional context (if relevant): {context}

    Provide a clear, student-friendly response.
    """

    # Generate bot reply
    response = genai.GenerativeModel("gemini-3.8-flash").generate_content(prompt)
    bot_reply = response.text.strip()

    # Save bot reply
    ChatMessage.objects.create(user=request.user, sender="bot", message=bot_reply)

    return JsonResponse({"reply": bot_reply})
