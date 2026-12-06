from django.db import models

from django.contrib.auth.models import User


class Tag(models.Model):
    name = models.TextField(unique=True)


class Recipe(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    title = models.TextField()
    ingredients = models.TextField()
    instructions = models.TextField()
    tags = models.ManyToManyField(Tag)


class Review(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    recipe = models.ForeignKey(Recipe, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    title = models.TextField()
    content = models.TextField()
    rating = models.IntegerField()
