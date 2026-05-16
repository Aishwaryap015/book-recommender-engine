from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import login, authenticate, logout, get_user_model
from django.views.decorators.csrf import csrf_exempt
import json
import pandas as pd
import random

User = get_user_model()

# =========================================================
# 🧠 LOAD DATASET
# =========================================================
try:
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
    title_col = next((c for c in ['Book-Title', 'title', 'Title'] if c in df.columns), None)
    author_col = next((c for c in ['Book-Author', 'author', 'Author'] if c in df.columns), None)
    image_col = next((c for c in ['Image-URL-M', 'Image-URL-L', 'Image-URL', 'image_url'] if c in df.columns), None)

    for _, row in df.iterrows():
        url = str(row.get(image_col, '')).strip()
        proxied_url = f"https://images.weserv.nl/?url={url}" if url.startswith('http') else "https://via.placeholder.com/150x225?text=No+Cover"
        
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

    all_books = format_books(data)

    # GET FILTERS
    category = request.GET.get('category')
    author = request.GET.get('author')
    language = request.GET.get('language')
    format_type = request.GET.get('format')

    filtered_books = all_books

    # =========================
    # CATEGORY FILTER
    # =========================

    if category:

        fiction_keywords = [
            'harry', 'hobbit', 'twilight',
            'gatsby', 'games', 'mockingbird'
        ]

        mystery_keywords = [
            'silent', 'murder', 'crime',
            'detective', 'mystery'
        ]

        romance_keywords = [
            'love', 'pride', 'romance',
            'heart'
        ]

        selfhelp_keywords = [
            'habit', 'mind', 'power',
            'success'
        ]

        category_filtered = []

        for book in filtered_books:

            title = book['title'].lower()

            if category == 'fiction':

                if any(word in title for word in fiction_keywords):
                    category_filtered.append(book)

            elif category == 'mystery':

                if any(word in title for word in mystery_keywords):
                    category_filtered.append(book)

            elif category == 'romance':

                if any(word in title for word in romance_keywords):
                    category_filtered.append(book)

            elif category == 'selfhelp':

                if any(word in title for word in selfhelp_keywords):
                    category_filtered.append(book)

        filtered_books = category_filtered

    # =========================
    # AUTHOR FILTER
    # =========================

    if author:

        filtered_books = [

            book for book in filtered_books

            if author.lower() in book['author'].lower()

        ]

    # =========================
    # LANGUAGE FILTER
    # =========================

    if language:

        filtered_books = [

            book for book in filtered_books

            if language.lower() == 'english'

        ]

    # =========================
    # FORMAT FILTER
    # =========================

    if format_type:

        filtered_books = filtered_books

    return render(request, 'index.html', {

        'all_books': filtered_books

    })
# =========================================================
# 👤 AUTHENTICATION VIEWS
# =========================================================
@csrf_exempt
def register_view(request):
    if request.method == 'POST':
        try:
            payload = json.loads(request.body)
            email = payload.get('email')
            password = payload.get('pass')
            
            if User.objects.filter(email=email).exists():
                return JsonResponse({'status': 'error', 'message': 'Email exists'}, status=400)

            user = User.objects.create_user(
                username=email, email=email, password=password,
                first_name=payload.get('first', ''), last_name=payload.get('last', '')
            )
            login(request, user)
            return JsonResponse({'status': 'success', 'initials': user.username[:2].upper()})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)
    return JsonResponse({'status': 'error'}, status=400)

@csrf_exempt
def login_view(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            user = authenticate(
                username=data.get('username'), 
                password=data.get('password')
            )
            if user is not None:
                login(request, user) # <--- THIS LINE updates the last_login in MongoDB
                return JsonResponse({'status': 'success'})
            return JsonResponse({'status': 'error', 'message': 'Invalid credentials'}, status=401)
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

@csrf_exempt
def guest_login_view(request):
    try:
        # get_or_create actually saves to MongoDB automatically
        user, created = DoodleUser.objects.get_or_create(
            username="guest_user@example.com",
            defaults={
                'first_name': 'Guest',
                'is_guest': True, # If you have this field
                'email': 'guest_user@example.com'
            }
        )
        login(request, user)
        return JsonResponse({'status': 'success', 'initials': 'G'})
    except Exception as e:
        return JsonResponse({'status': 'error', 'message': str(e)}, status=400)

def logout_view(request):
    logout(request)
    return redirect('index')


def book_detail(request, id):

    all_books = format_books(data)

    # Prevent crash if invalid id
    if id < 1 or id > len(all_books):
        return redirect('/')

    book = all_books[id - 1]

    return render(request, 'book_detail.html', {
        'book': book
    })