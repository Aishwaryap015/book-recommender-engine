from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth import (
    login,
    authenticate,
    logout,
    get_user_model
)
from django.views.decorators.csrf import csrf_exempt

import json
import pandas as pd
import random

User = get_user_model()

# =========================================================
# LOAD BOOK DATASET
# =========================================================

try:

    data = pd.read_csv(
        "data/Books.csv",
        nrows=500
    )

    print("✅ Books CSV Loaded Successfully.")

except Exception as e:

    print(f"Error loading CSV: {e}")

    data = pd.DataFrame()


# =========================================================
# CATEGORY DETECTION
# =========================================================

def detect_category(title):

    title = str(title).lower()

    category_keywords = {

        "manga": [
            "manga",
            "comic",
            "anime",
            "naruto",
            "one piece"
        ],

        "mystery": [
            "mystery",
            "detective",
            "secret",
            "silent"
        ],

        "crime": [
            "crime",
            "murder",
            "killer",
            "criminal"
        ],

        "leadership": [
            "leader",
            "leadership",
            "management",
            "success"
        ],

        "mythology": [
            "mythology",
            "god",
            "legend",
            "myth"
        ],

        "children": [
            "children",
            "kids",
            "child",
            "fairy"
        ],

        "romance": [
            "love",
            "heart",
            "romance",
            "pride"
        ],

        "fiction": [
            "harry",
            "hobbit",
            "gatsby",
            "mockingbird"
        ],

        "selfhelp": [
            "habit",
            "power",
            "mind",
            "success"
        ],

        "oldage": [
            "old",
            "age",
            "aging"
        ],

        "struggle": [
            "struggle",
            "journey",
            "life"
        ]
    }

    for category, keywords in category_keywords.items():

        if any(word in title for word in keywords):

            return category

    return "general"


# =========================================================
# FORMAT BOOKS
# =========================================================

def format_books(df):

    books = []

    title_col = next(
        (
            c for c in
            ["Book-Title", "title", "Title"]
            if c in df.columns
        ),
        None
    )

    author_col = next(
        (
            c for c in
            ["Book-Author", "author", "Author"]
            if c in df.columns
        ),
        None
    )

    image_col = next(
        (
            c for c in
            [
                "Image-URL-M",
                "Image-URL-L",
                "Image-URL",
                "image_url"
            ]
            if c in df.columns
        ),
        None
    )

    isbn_col = next(
        (
            c for c in
            ["ISBN", "isbn"]
            if c in df.columns
        ),
        None
    )

    for index, row in df.iterrows():

        url = str(
            row.get(image_col, "")
        ).strip() if image_col else ""

        proxied_url = (

            f"https://images.weserv.nl/?url={url}"

            if url.startswith("http")

            else "/static/fallback-book.png"
        )

        title = str(
            row.get(title_col, "Unknown Title")
        ).strip() if title_col else "Unknown Title"

        author = str(
            row.get(author_col, "Unknown Author")
        ).strip() if author_col else "Unknown Author"

        isbn = str(
            row.get(isbn_col, "")
        ).strip() if isbn_col else ""

        category = detect_category(title)

        books.append({

            "id": index + 1,

            "isbn": isbn,

            "title": title,

            "author": author,

            "image_url": proxied_url,

            "category": category,

            "language": "english",

            "format": "book"
        })

    return books


# =========================================================
# FILTER HELPER
# =========================================================

def filter_by_keywords(books, keywords):

    return [

        book for book in books

        if any(

            keyword.lower() in book["title"].lower()

            or keyword.lower() in book["author"].lower()

            or keyword.lower() in book["category"].lower()

            for keyword in keywords
        )
    ]


# =========================================================
# HOME PAGE
# =========================================================

def index(request):

    all_books = format_books(data)

    filtered_books = all_books

    # =====================================================
    # SEARCH & FILTERS
    # =====================================================

    query = request.GET.get(
        "q",
        ""
    ).strip().lower()

    category = request.GET.get(
        "category",
        ""
    ).strip().lower()

    author = request.GET.get(
        "author",
        ""
    ).strip().lower()

    language = request.GET.get(
        "language",
        ""
    ).strip().lower()

    format_type = request.GET.get(
        "format",
        ""
    ).strip().lower()

    subcategory = request.GET.get(
        "subcategory",
        ""
    ).strip().lower()

    section = request.GET.get(
        "section",
        ""
    ).strip().lower()

    # =====================================================
    # SEARCH FUNCTIONALITY
    # =====================================================

    if query:

        query_words = query.split()

        filtered_books = [

            book for book in filtered_books

            if (

                query in book["title"].lower()

                or query in book["author"].lower()

                or query in book["isbn"].lower()

                or query in book["category"].lower()

                or any(

                    word in book["title"].lower()

                    or word in book["author"].lower()

                    or word in book["category"].lower()

                    for word in query_words
                )
            )
        ]

    # =====================================================
    # CATEGORY FILTER
    # =====================================================

    if category:

        filtered_books = [

            book for book in filtered_books

            if category == book["category"].lower()
        ]

    # =====================================================
    # AUTHOR FILTER
    # =====================================================

    if author:

        filtered_books = [

            book for book in filtered_books

            if author in book["author"].lower()
        ]

    # =====================================================
    # LANGUAGE FILTER
    # =====================================================

    if language:

        filtered_books = [

            book for book in filtered_books

            if language == book["language"].lower()
        ]

    # =====================================================
    # FORMAT FILTER
    # =====================================================

    if format_type:

        filtered_books = [

            book for book in filtered_books

            if format_type == book["format"].lower()
        ]

    # =====================================================
    # SUBCATEGORY FILTER
    # =====================================================

    if subcategory:

        filtered_books = [

            book for book in filtered_books

            if subcategory in book["category"].lower()
        ]

    # =====================================================
    # DISTRIBUTED SECTIONS
    # =====================================================

    sections = {

      "top_local_vibes":
    all_books[0:20],

        "youth_bestsellers":
            filter_by_keywords(
                all_books,
                ["young", "youth", "teen", "school"]
            )[:20],

      "manga":
    all_books[40:60],

        "mystery":
            filter_by_keywords(
                all_books,
                ["mystery", "detective", "secret"]
            )[:20],

        "leadership":
            filter_by_keywords(
                all_books,
                ["leader", "leadership", "management"]
            )[:20],

        "mythology":
            filter_by_keywords(
                all_books,
                ["mythology", "god", "legend"]
            )[:20],

        "crime":
            filter_by_keywords(
                all_books,
                ["crime", "killer", "murder"]
            )[:20],

        "old_age":
            filter_by_keywords(
                all_books,
                ["old", "age", "aging"]
            )[:20],

        "children_favorites":
            filter_by_keywords(
                all_books,
                ["children", "kids", "child"]
            )[:20],

        "struggle_journey":
            filter_by_keywords(
                all_books,
                ["struggle", "journey", "life"]
            )[:20],

       "trending":
    all_books[20:40],

        "top_rated":
            random.sample(
                all_books,
                min(50, len(all_books))
            )
    }

    # =====================================================
    # SEE ALL FUNCTIONALITY
    # =====================================================

    if section and section in sections:

        filtered_books = sections[section]

    # =====================================================
    # USER PERSONALIZATION
    # =====================================================

    recently_viewed = []

    personalized_books = []

    if request.user.is_authenticated:

        recently_viewed = getattr(
            request.user,
            "recently_viewed",
            []
        ) or []

        preferences = getattr(
            request.user,
            "reading_preferences",
            []
        ) or []

        if preferences:

            personalized_books = sorted(

                [
                    book for book in all_books

                    if book["category"] in preferences
                ],

                key=lambda x:
                    preferences.count(x["category"]),

                reverse=True

            )[:20]

        else:

            personalized_books = random.sample(
                all_books,
                min(10, len(all_books))
            )

    return render(

        request,

        "index.html",

     {

    "all_books": filtered_books,

    "sections": sections,

    "top_local_vibes":
        sections["top_local_vibes"],

    "youth_bestsellers":
        sections["youth_bestsellers"],

    "manga_books":
        sections["manga"],

    "mystery_books":
        sections["mystery"],

    "leadership_books":
        sections["leadership"],

    "mythology_books":
        sections["mythology"],

    "crime_books":
        sections["crime"],

    "old_age_books":
        sections["old_age"],

    "children_books":
        sections["children_favorites"],

    "struggle_books":
        sections["struggle_journey"],

    "recently_viewed": recently_viewed,

    "personalized_books": personalized_books,

    "query": query
}
    )


# =========================================================
# REGISTER
# =========================================================

@csrf_exempt
def register_view(request):

    if request.method == "POST":

        try:

            payload = json.loads(request.body)

            email = payload.get("email")

            password = payload.get("pass")

            first_name = payload.get("first", "")

            last_name = payload.get("last", "")

            if not email or not password:

                return JsonResponse({

                    "status": "error",

                    "message":
                        "Email and password are required"

                }, status=400)

            if User.objects.filter(email=email).exists():

                return JsonResponse({

                    "status": "error",

                    "message": "Email already exists"

                }, status=400)

            user = User.objects.create_user(

                username=email,

                email=email,

                password=password,

                first_name=first_name,

                last_name=last_name
            )

            login(request, user)

            return JsonResponse({

                "status": "success",

                "initials":
                    user.username[:2].upper()
            })

        except Exception as e:

            return JsonResponse({

                "status": "error",

                "message": str(e)

            }, status=400)

    return JsonResponse({

        "status": "error"

    }, status=400)


# =========================================================
# LOGIN
# =========================================================

@csrf_exempt
def login_view(request):

    if request.method == "POST":

        try:

            payload = json.loads(request.body)

            username = payload.get("username")

            password = payload.get("password")

            user = authenticate(

                username=username,

                password=password
            )

            if user is not None:

                login(request, user)

                return JsonResponse({

                    "status": "success",

                    "initials":
                        user.username[:2].upper()
                })

            return JsonResponse({

                "status": "error",

                "message": "Invalid credentials"

            }, status=401)

        except Exception as e:

            return JsonResponse({

                "status": "error",

                "message": str(e)

            }, status=400)

    return JsonResponse({

        "status": "error"

    }, status=400)


# =========================================================
# GUEST LOGIN
# =========================================================

@csrf_exempt
def guest_login_view(request):

    try:

        user, created = User.objects.get_or_create(

            username="guest_user@example.com",

            defaults={

                "email":
                    "guest_user@example.com",

                "first_name":
                    "Guest",

                "is_guest":
                    True
            }
        )

        if created:

            user.set_password("Guest@123")

            user.save()

        login(request, user)

        return JsonResponse({

            "status": "success",

            "initials": "G"
        })

    except Exception as e:

        return JsonResponse({

            "status": "error",

            "message": str(e)

        }, status=400)


# =========================================================
# LOGOUT
# =========================================================

def logout_view(request):

    logout(request)

    return redirect("index")


# =========================================================
# BOOK DETAIL PAGE
# =========================================================

def book_detail(request, id):

    all_books = format_books(data)

    if id < 1 or id > len(all_books):

        return redirect("/")

    book = all_books[id - 1]

    # =====================================================
    # USER ACTIVITY TRACKING
    # =====================================================

    if request.user.is_authenticated:

        try:

            recently_viewed = getattr(
                request.user,
                "recently_viewed",
                []
            ) or []

            most_visited_books = getattr(
                request.user,
                "most_visited_books",
                {}
            ) or {}

            most_visited_categories = getattr(
                request.user,
                "most_visited_categories",
                {}
            ) or {}

            reading_preferences = getattr(
                request.user,
                "reading_preferences",
                []
            ) or []

            book_data = {

                "id": book["id"],

                "title": book["title"],

                "author": book["author"],

                "image_url": book["image_url"],

                "category": book["category"]
            }

            # REMOVE DUPLICATE ENTRY

            recently_viewed = [

                item for item in recently_viewed

                if item.get("id") != book["id"]
            ]

            # INSERT NEW ENTRY

            recently_viewed.insert(0, book_data)

            # TRACK VISITS

            is_new_book = str(book["id"]) not in most_visited_books

            most_visited_books[
                str(book["id"])
            ] = (

                most_visited_books.get(
                    str(book["id"]),
                    0
                ) + 1
            )

            # TRACK CATEGORY

            most_visited_categories[
                book["category"]
            ] = (

                most_visited_categories.get(
                    book["category"],
                    0
                ) + 1
            )

            # TRACK PREFERENCES

            if (
                book["category"]
                not in reading_preferences
            ):

                reading_preferences.append(
                    book["category"]
                )

            # SAVE USER DATA

            request.user.recently_viewed = recently_viewed[:20]

            request.user.most_visited_books = most_visited_books

            request.user.most_visited_categories = most_visited_categories

            request.user.reading_preferences = reading_preferences[:10]

            if is_new_book:

                request.user.books_read += 1

            request.user.save()

        except Exception as e:

            print(
                "Activity tracking error:",
                e
            )

    return render(

        request,

        "book_detail.html",

        {
            "book": book
        }
    )

def section_page(request, section_name):

    all_books = format_books(data)

    sections = {

        "top_local_vibes":
            all_books[0:20],

        "youth_bestsellers":
            filter_by_keywords(
                all_books,
                ["young", "youth", "teen", "school"]
            )[:20],

        "manga":
            filter_by_keywords(
                all_books,
                ["manga", "anime", "comic", "naruto", "one piece"]
            )[:20],

        "mystery":
            filter_by_keywords(
                all_books,
                ["mystery", "detective", "secret"]
            )[:20],

        "leadership":
            filter_by_keywords(
                all_books,
                ["leader", "leadership", "management"]
            )[:20],

        "mythology":
            filter_by_keywords(
                all_books,
                ["mythology", "god", "legend"]
            )[:20],

        "crime":
            filter_by_keywords(
                all_books,
                ["crime", "killer", "murder"]
            )[:20],

        "old_age":
            filter_by_keywords(
                all_books,
                ["old", "age", "aging"]
            )[:20],

        "children_favorites":
            filter_by_keywords(
                all_books,
                ["children", "kids", "child"]
            )[:20],

        "struggle_journey":
            filter_by_keywords(
                all_books,
                ["struggle", "journey", "life"]
            )[:20],

        "top_rated":
            random.sample(
                all_books,
                min(50, len(all_books))
            )
    }

    books = sections.get(section_name, [])

    return render(

        request,

        "section_page.html",

        {
            "books": books,
            "section_name":
                section_name.replace("_", " ").title()
        }
    )

def section_page(request, section_name):

    all_books = format_books(data)

    sections = {

        "top-local-vibes":
            all_books[0:20],

        "youth-bestsellers":
            filter_by_keywords(
                all_books,
                ["young", "youth", "teen", "school"]
            )[:20],

        "manga-world":
            filter_by_keywords(
                all_books,
                ["manga", "anime", "comic", "naruto", "one piece"]
            )[:20],

        "mystery-vault":
            filter_by_keywords(
                all_books,
                ["mystery", "detective", "secret"]
            )[:20],

        "leadership":
            filter_by_keywords(
                all_books,
                ["leader", "leadership", "management"]
            )[:20],

        "mythology":
            filter_by_keywords(
                all_books,
                ["mythology", "god", "legend"]
            )[:20],

        "crime-chronicles":
            filter_by_keywords(
                all_books,
                ["crime", "killer", "murder"]
            )[:20],

        "old-age-wisdom":
            filter_by_keywords(
                all_books,
                ["old", "age", "aging"]
            )[:20],

        "children-favourites":
            filter_by_keywords(
                all_books,
                ["children", "kids", "child"]
            )[:20],

        "struggle-journeys":
            filter_by_keywords(
                all_books,
                ["struggle", "journey", "life"]
            )[:20],

        "top-rated":
            random.sample(
                all_books,
                min(50, len(all_books))
            )
    }

    books = sections.get(section_name, [])

    return render(

        request,

        "section_page.html",

        {
            "books": books,
            "section_name":
                section_name.replace("-", " ").title()
        }
    )