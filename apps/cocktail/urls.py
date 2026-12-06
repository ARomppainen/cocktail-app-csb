from django.urls import path

from . import views

urlpatterns = [
    path("", views.Index.as_view(), name="index"),
    path("login", views.Login.as_view(), name="login"),
    path("logout", views.Logout.as_view(), name="logout"),
    path("register", views.Register.as_view(), name="register"),
    path("recipes", views.Recipes.as_view(), name="recipes"),
    path("recipes/new", views.NewRecipe.as_view(), name="recipe_new"),
    path(
        "recipes/<int:recipe_id>", views.RecipeDetails.as_view(), name="recipe_details"
    ),
    path(
        "recipes/<int:recipe_id>/update",
        views.UpdateRecipe.as_view(),
        name="recipe_update",
    ),
    path(
        "recipes/<int:recipe_id>/delete",
        views.DeleteRecipe.as_view(),
        name="recipe_delete",
    ),
    path(
        "recipes/<int:recipe_id>/review/new",
        views.NewReview.as_view(),
        name="review_new",
    ),
    path(
        "recipes/<int:recipe_id>/review/update",
        views.UpdateReview.as_view(),
        name="review_update",
    ),
    path("users/<int:user_id>", views.UserDetails.as_view(), name="user_details"),
]
