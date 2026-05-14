from django.contrib import admin
from django.utils.html import format_html
from .models import Book

@admin.register(Book)
class BookAdmin(admin.ModelAdmin):
    # Professional list display
    list_display = ('cover_image', 'title', 'author', 'year', 'average_rating', 'isbn')
    
    # 1. THE BEAUTIFUL FIX:
    # This turns the messy list into a clean, compact area. 
    # It prevents the vertical list from stretching your page.
    list_filter = (
        ('year', admin.AllValuesFieldListFilter),
        ('average_rating', admin.AllValuesFieldListFilter),
    )
    
    # 2. POWER SEARCH: 
    # This acts as your main "Filter" button—just type and it filters.
    search_fields = ('title', 'author', 'isbn', 'year')
    
    # 3. PERFORMANCE: 
    # Keeps the page from freezing on your ThinkPad
    list_per_page = 20
    show_full_result_count = False

    def cover_image(self, obj):
        if obj.image_url:
            return format_html('<img src="{}" style="width: 45px; height: auto; border-radius: 4px;" />', obj.image_url)
        return "No Image"
    
    cover_image.short_description = 'Cover'