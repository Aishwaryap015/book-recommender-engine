from django.db import models
from django.contrib.auth.models import AbstractUser


class DoodleUser(AbstractUser):
    """
    Custom User Model
    """

    # Guest Account Flag
    is_guest = models.BooleanField(default=False)

    # Stores selected interests/books
    interests = models.JSONField(default=list, blank=True)

    # Profile Stats
    coins = models.IntegerField(default=50)
    books_read = models.IntegerField(default=0)

    def __str__(self):
        return f"{self.username} ({'Guest' if self.is_guest else 'Member'})"


class Book(models.Model):
    """
    Book Model
    """

    title = models.CharField(max_length=500)

    author = models.CharField(max_length=500)

    image_url = models.URLField(
        max_length=1000,
        blank=True,
        null=True
    )

    def __str__(self):
        return self.title