import logging

from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.models import User
from django.core.paginator import Paginator
from django.db import IntegrityError
from django.db.models import Avg, BooleanField
from django.db.models.expressions import RawSQL
from django.http import HttpRequest, HttpResponseBadRequest
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import View

from .models import Recipe, Review, Tag
from . import forms

LOGGER = logging.getLogger(__name__)

class Index(View):
    def get(self, request: HttpRequest):
        recipes = (
            Recipe.objects.annotate(avg_rating=Avg("review__rating"))
            .select_related("user")
            .prefetch_related("tags")
            .order_by("-created_at")[:5]
        )
        reviews = (
            Review.objects.select_related("user")
            .select_related("recipe")
            .order_by("-created_at")[:5]
        )

        return render(
            request,
            "index.html",
            {"recipes": recipes, "reviews": reviews},
        )


class Login(View):
    def get(self, request: HttpRequest):
        return render(request, "login.html", {"form": forms.LoginForm()})

    def post(self, request: HttpRequest):
        form = forms.LoginForm(request.POST)
        if not form.is_valid():
            return render(request, "login.html", {"form": form})

        username = form.cleaned_data["username"]
        password = form.cleaned_data["password"]

        # user = authenticate(request, username=username, password=password)
        user = User.objects.filter(username=username, password=password).first()
        if user is None:
            LOGGER.error("Attempted login with username '%s'", username)
            form.add_error(None, "Incorrect username or password")
            return render(request, "login.html", {"form": form})

        login(request, user)
        LOGGER.info("User '%s' logged in", username)

        return redirect("index")


class Logout(LoginRequiredMixin, View):
    def post(self, request: HttpRequest):
        LOGGER.info("User '%s' logged out", request.user.username)
        logout(request)
        return redirect("index")


class Register(View):
    def get(self, request: HttpRequest):
        return render(request, "register.html", {"form": forms.RegistrationForm()})

    def post(self, request: HttpRequest):
        form = forms.RegistrationForm(request.POST)
        if not form.is_valid():
            return render(request, "register.html", {"form": form})

        username = form.cleaned_data["username"]
        password = form.cleaned_data["password"]
        password2 = form.cleaned_data["password2"]

        if password != password2:
            form.add_error(None, "The passwords did not match")
            return render(request, "register.html", {"form": form})

        try:
            # user = User.objects.create_user(username=username, password=password)
            user = User(username=username, password=password)
            user.save()
            login(request, user)
            return redirect("index")
        except IntegrityError:
            form.add_error(None, "Username not available")
            return render(request, "register.html", {"form": form})


class Recipes(View):
    def get(self, request: HttpRequest):
        query = request.GET.get("query", "")
        page = int(request.GET.get("page", "1"))

        recipes = (
            Recipe.objects.annotate(avg_rating=Avg("review__rating"))
            .select_related("user")
            .prefetch_related("tags")
            .order_by("-created_at")
        )
        if query:
            # recipes = recipes.filter(title__contains=query)
            recipes = recipes.filter(
                RawSQL(
                    f"cocktail_recipe.title LIKE '%{query}%'",
                    [],
                    output_field=BooleanField(),
                )
            )

        return render(
            request,
            "recipes.html",
            {
                "recipes": Paginator(recipes, 20).page(page),
                "query": query,
            },
        )


class NewRecipe(LoginRequiredMixin, View):
    def get(self, request: HttpRequest):
        return render(request, "recipe_new.html", {"form": forms.RecipeForm()})

    def post(self, request: HttpRequest):
        form = forms.RecipeForm(request.POST)

        if not form.is_valid():
            return render(request, "recipe_new.html", {"form": form})

        title = form.cleaned_data["title"]
        ingredients = form.cleaned_data["ingredients"]
        instructions = form.cleaned_data["instructions"]
        tag_ids = form.cleaned_data["tags"]

        tags = Tag.objects.filter(pk__in=tag_ids)

        recipe = Recipe(
            title=title,
            ingredients=ingredients,
            instructions=instructions,
            user=request.user,
        )
        recipe.save()
        recipe.tags.set(tags)
        return redirect("recipe_details", recipe_id=recipe.id)


class RecipeDetails(View):
    def get(self, request: HttpRequest, recipe_id: int):
        page = int(request.GET.get("page", "1"))
        recipe = get_object_or_404(
            Recipe.objects.annotate(avg_rating=Avg("review__rating"))
            .select_related("user")
            .prefetch_related("tags")
            .filter(pk=recipe_id)
        )

        user_review = (
            Review.objects.filter(recipe=recipe, user=request.user).first()
            if request.user.is_authenticated
            else None
        )

        reviews = Review.objects.select_related("user").filter(recipe=recipe)
        if request.user.is_authenticated:
            reviews = reviews.exclude(user=request.user)

        return render(
            request,
            "recipe_details.html",
            {
                "recipe": recipe,
                "user_review": user_review,
                "reviews": Paginator(reviews, 10).page(page),
            },
        )


class UpdateRecipe(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, recipe_id: int):
        # recipe = get_object_or_404(Recipe, pk=recipe_id, user=request.user)
        recipe = get_object_or_404(Recipe, pk=recipe_id)
        form = forms.RecipeForm(
            initial={
                "title": recipe.title,
                "ingredients": recipe.ingredients,
                "instructions": recipe.instructions,
                "tags": list(recipe.tags.values_list("pk", flat=True)),
            }
        )

        return render(
            request,
            "recipe_update.html",
            {"form": form, "recipe_id": recipe.id},
        )

    def post(self, request: HttpRequest, recipe_id: int):
        # recipe = get_object_or_404(Recipe, pk=recipe_id, user=request.user)
        recipe = get_object_or_404(Recipe, pk=recipe_id)
        form = forms.RecipeForm(request.POST)

        if not form.is_valid():
            return render(
                request, "recipe_update.html", {"form": form, "recipe_id": recipe.id}
            )

        title = form.cleaned_data["title"]
        ingredients = form.cleaned_data["ingredients"]
        instructions = form.cleaned_data["instructions"]
        tag_ids = form.cleaned_data["tags"]

        tags = Tag.objects.filter(pk__in=tag_ids)

        recipe.title = title
        recipe.ingredients = ingredients
        recipe.instructions = instructions
        recipe.save()
        recipe.tags.set(tags)

        return redirect("recipe_details", recipe_id=recipe.id)


class DeleteRecipe(LoginRequiredMixin, View):
    def post(self, request: HttpRequest, recipe_id: int):
        recipe = get_object_or_404(
            Recipe.objects.filter(pk=recipe_id).filter(user=request.user)
        )
        recipe.delete()
        return redirect("recipes")


class NewReview(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, recipe_id: int):
        recipe = get_object_or_404(
            Recipe.objects.exclude(user=request.user).filter(pk=recipe_id)
        )

        return render(
            request,
            "review_new.html",
            {"form": forms.ReviewForm(), "recipe": recipe, "recipe_id": recipe.id},
        )

    def post(self, request: HttpRequest, recipe_id: int):
        recipe = get_object_or_404(
            Recipe.objects.exclude(user=request.user).filter(pk=recipe_id)
        )

        old_review = Review.objects.filter(recipe=recipe, user=request.user)
        if old_review.exists():
            return HttpResponseBadRequest()

        form = forms.ReviewForm(request.POST)
        if not form.is_valid():
            return render(
                request,
                "review_new.html",
                {"form": form, "recipe": recipe, "recipe_id": recipe.id},
            )

        title = form.cleaned_data["title"]
        content = form.cleaned_data["content"]
        rating = form.cleaned_data["rating"]

        review = Review(
            title=title,
            content=content,
            rating=rating,
            user=request.user,
            recipe=recipe,
        )
        review.save()

        return redirect("recipe_details", recipe_id=recipe.id)


class UpdateReview(LoginRequiredMixin, View):
    def get(self, request: HttpRequest, recipe_id: int):
        recipe = get_object_or_404(Recipe, pk=recipe_id)
        review = get_object_or_404(Review, recipe=recipe, user=request.user)

        form = forms.ReviewForm(
            initial={
                "title": review.title,
                "content": review.content,
                "rating": review.rating,
            }
        )

        return render(
            request,
            "review_update.html",
            {"form": form, "recipe": recipe, "recipe_id": recipe.id},
        )

    def post(self, request: HttpRequest, recipe_id: int):
        recipe = get_object_or_404(Recipe, pk=recipe_id)
        review = get_object_or_404(Review, recipe_id=recipe_id, user=request.user)

        form = forms.ReviewForm(request.POST)
        if not form.is_valid():
            return render(
                request,
                "review_update.html",
                {"form": form, "recipe": recipe, "recipe_id": recipe.id},
            )

        title = form.cleaned_data["title"]
        content = form.cleaned_data["content"]
        rating = form.cleaned_data["rating"]

        review.title = title
        review.content = content
        review.rating = rating
        review.save()

        return redirect("recipe_details", recipe_id=recipe.id)


class UserDetails(View):
    def get(self, request: HttpRequest, user_id: int):
        user = get_object_or_404(User, pk=user_id)

        recipes_page = int(request.GET.get("recipes_page", "1"))
        reviews_page = int(request.GET.get("reviews_page", "1"))

        recipes_per_page = 20
        reviews_per_page = 10

        recipes = Paginator(
            Recipe.objects.annotate(avg_rating=Avg("review__rating"))
            .select_related("user")
            .prefetch_related("tags")
            .filter(user=user)
            .order_by("-created_at"),
            recipes_per_page,
        ).page(recipes_page)

        reviews = Paginator(
            Review.objects.select_related("user")
            .filter(user=user)
            .order_by("-created_at"),
            reviews_per_page,
        ).page(reviews_page)

        return render(
            request,
            "user_details.html",
            {"user_info": user, "recipes": recipes, "reviews": reviews},
        )
