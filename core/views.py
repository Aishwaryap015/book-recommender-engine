from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout, get_user_model
from django.views.decorators.csrf import csrf_exempt
import json
import re

# Fetch the custom user model (DoodleUser)
User = get_user_model()

@csrf_exempt
def register_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        p = data.get('pass')
        c = data.get('confirm')
        
        # Password Validation (Abcd@5 rule)
        if p != c:
            return JsonResponse({'status': 'error', 'message': "password doesn't matched"}, status=400)
        
        regex = r'^(?=.*[A-Z])(?=.*[!@#$%^&*()_+\-=\[\]{};\'":\\|,.<>\/?]).{6,}$'
        if not re.match(regex, p):
            return JsonResponse({'status': 'error', 'message': "Invalid format (Abcd@5)"}, status=400)

        user = User.objects.create_user(
            username=data.get('email'), email=data.get('email'), password=p,
            first_name=data.get('first'), last_name=data.get('last'), is_guest=False
        )
        login(request, user)
        return JsonResponse({'status': 'success', 'initials': (user.first_name[0]+user.last_name[0]).upper()})

@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        user = authenticate(username=data.get('username'), password=data.get('password'))
        if user:
            login(request, user)
            initials = "G" if user.is_guest else (user.first_name[0]+user.last_name[0]).upper()
            return JsonResponse({'status': 'success', 'initials': initials})
        return JsonResponse({'status': 'error', 'message': 'Invalid Credentials'}, status=401)

@csrf_exempt
def guest_login_view(request):
    user, _ = User.objects.get_or_create(username="Guest_User", defaults={'is_guest': True, 'first_name': 'Guest'})
    login(request, user)
    return JsonResponse({'status': 'success', 'initials': 'G'})
@csrf_exempt
def register_view(request):
    # ... previous validation code ...
    user = User.objects.create_user(
        username=email, 
        password=password, 
        first_name=first, 
        last_name=last
    )
    # This automatically creates a record in your MongoDB 'users' collection
    user.save() 
    login(request, user)
    return JsonResponse({'status': 'success'})

@csrf_exempt
def guest_login_view(request):
    # Guest user logic
    user, _ = User.objects.get_or_create(username="Guest_User", defaults={'is_guest': True})
    login(request, user)
    return JsonResponse({'status': 'success', 'initials': 'G'})