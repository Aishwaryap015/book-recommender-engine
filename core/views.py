from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout, get_user_model
from django.views.decorators.csrf import csrf_exempt
import json
import re

User = get_user_model()


# HOME PAGE
def index(request):
    return render(request, 'index.html')


# REGISTER
@csrf_exempt
def register_view(request):

    if request.method == 'POST':

        data = json.loads(request.body)

        first = data.get('first')
        last = data.get('last')
        email = data.get('email')

        password = data.get('pass')
        confirm = data.get('confirm')

        # Password match check
        if password != confirm:
            return JsonResponse({
                'status': 'error',
                'message': "Passwords do not match"
            }, status=400)

        # Password validation
        regex = r'^(?=.*[A-Z])(?=.*[!@#$%^&*()_+\-=\[\]{};\'":\\|,.<>\/?]).{6,}$'

        if not re.match(regex, password):
            return JsonResponse({
                'status': 'error',
                'message': "Invalid format (Example: Abcd@5)"
            }, status=400)

        # User already exists
        if User.objects.filter(username=email).exists():
            return JsonResponse({
                'status': 'error',
                'message': "User already exists"
            }, status=400)

        # Create user
        user = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first,
            last_name=last,
            is_guest=False
        )

        user.save()

        login(request, user)

        initials = (
            user.first_name[:1] +
            user.last_name[:1]
        ).upper()

        return JsonResponse({
            'status': 'success',
            'initials': initials
        })


# LOGIN
@csrf_exempt
def login_view(request):

    if request.method == 'POST':

        data = json.loads(request.body)

        email = data.get('username')
        password = data.get('password')

        user = authenticate(
            username=email,
            password=password
        )

        if user:

            login(request, user)

            if user.is_guest:
                initials = "G"
            else:
                initials = (
                    user.first_name[:1] +
                    user.last_name[:1]
                ).upper()

            return JsonResponse({
                'status': 'success',
                'initials': initials
            })

        return JsonResponse({
            'status': 'error',
            'message': 'Invalid Credentials'
        }, status=401)


# GUEST LOGIN
@csrf_exempt
def guest_login_view(request):

    user, created = User.objects.get_or_create(
        username="Guest_User",
        defaults={
            'is_guest': True,
            'first_name': 'Guest'
        }
    )

    login(request, user)

    return JsonResponse({
        'status': 'success',
        'initials': 'G'
    })


# LOGOUT
def logout_view(request):

    logout(request)

    return JsonResponse({
        'status': 'success'
    })

@csrf_exempt
def save_preferences(request):

    if request.method == "POST":

        return JsonResponse({
            "status": "success",
            "message": "Preferences saved successfully"
        })

    return JsonResponse({
        "status": "error"
    }, status=400)