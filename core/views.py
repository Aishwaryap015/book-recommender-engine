from django.shortcuts import render
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout, get_user_model
from django.views.decorators.csrf import csrf_exempt

import json
import re
import pandas as pd
import random

User = get_user_model()

# =========================================================
# 🧠 LOAD DATASET (Limited to 100 for Performance)
# =========================================================
try:
    # We load it here once so it's ready for all requests
    data = pd.read_csv('data/Books.csv', nrows=100)
    print("✅ Books CSV Loaded Successfully.")
except Exception as e:
    print(f"Error loading CSV: {e}")
    data = pd.DataFrame()

# =========================================================
# 📚 HELPER: FORMAT BOOKS
# =========================================================
def format_books(df):
    books = []
    
    # Detect the correct column names automatically
    title_col = next((c for c in ['Book-Title', 'title', 'Title'] if c in df.columns), None)
    author_col = next((c for c in ['Book-Author', 'author', 'Author'] if c in df.columns), None)
    image_col = next((c for c in ['Image-URL-M', 'Image-URL-L', 'Image-URL', 'image_url'] if c in df.columns), None)

    for _, row in df.iterrows():
        url = str(row.get(image_col, '')).strip()
        
        # Use weserv proxy to bypass Goodreads 403 Forbidden errors
        proxied_url = (
            f"https://images.weserv.nl/?url={url}" 
            if url and url.startswith('http') else 
            "https://via.placeholder.com/150x225?text=No+Cover"
        )

        books.append({
            'title': str(row.get(title_col, 'Unknown Title')),
            'author': str(row.get(author_col, 'Unknown Author')),
            'image_url': proxied_url
        })
    return books

# =========================================================
# 🏠 HOME PAGE
# =========================================================
def index(request):
    all_books = []
    trending_books = []
    popular_books = []
    arrivals_books = []

    if not data.empty:
        all_books = format_books(data)

        if all_books:
            # Randomly sample for variety on each refresh
            trending_books = random.sample(all_books, min(len(all_books), 15))
            popular_books = random.sample(all_books, min(len(all_books), 12))
            arrivals_books = all_books[:10]  # Just take the first 10 for arrivals

            print(f"📖 Page loaded with {len(all_books)} books.")

    context = {
        'trending_books': trending_books,
        'popular_books': popular_books,
        'arrivals_books': arrivals_books,
        'all_books': all_books,
        'user': request.user
    }
    return render(request, 'index.html', context)

# =========================================================
# 👤 USER AUTHENTICATION (REGISTER)
# =========================================================
@csrf_exempt
def register_view(request):
    if request.method == 'POST':
        try:
            payload = json.loads(request.body)
            first = payload.get('first')
            last = payload.get('last')
            email = payload.get('email')
            password = payload.get('pass')
            confirm = payload.get('confirm')

            if not first or not email or not password:
                return JsonResponse({'status': 'error', 'message': 'All fields required'}, status=400)

            if password != confirm:
                return JsonResponse({'status': 'error', 'message': 'Passwords do not match'}, status=400)

            if User.objects.filter(email=email).exists():
                return JsonResponse({'status': 'error', 'message': 'Email already exists'}, status=400)

            user = User.objects.create_user(
                username=email,
                email=email,
                password=password,
                first_name=first,
                last_name=last
            )
            login(request, user)
            
            initials = (user.first_name[:1] + user.last_name[:1]).upper() if user.first_name else "U"
            return JsonResponse({'status': 'success', 'initials': initials})

        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid Request'}, status=400)

# =========================================================
# 🔑 LOGIN
# =========================================================
@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        try:
            payload = json.loads(request.body)
            email = payload.get('username')
            password = payload.get('password')

            user = authenticate(username=email, password=password)
            if user:
                login(request, user)
                initials = (user.first_name[:1] + user.last_name[:1]).upper() if user.first_name else "U"
                return JsonResponse({'status': 'success', 'initials': initials})
            
            return JsonResponse({'status': 'error', 'message': 'Invalid Credentials'}, status=401)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error', 'message': 'Invalid Request'}, status=400)

# =========================================================
# 🔓 GUEST & LOGOUT
# =========================================================
@csrf_exempt
def guest_login_view(request):
    user, _ = User.objects.get_or_create(username="Guest_User", defaults={'first_name': 'Guest'})
    login(request, user)
    return JsonResponse({'status': 'success', 'initials': 'G'})

def logout_view(request):
    logout(request)
    return JsonResponse({'status': 'success'})

@csrf_exempt
def save_preferences(request):
    return JsonResponse({"status": "success", "message": "Preferences saved"})