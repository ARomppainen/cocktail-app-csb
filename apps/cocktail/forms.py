from django import forms
from django.contrib.auth.password_validation import validate_password
from .models import Tag

USERNAME_MAX_LENGTH = 20
PASSWORD_MAX_LENGTH = 512
RECIPE_TITLE_MAX_LENGTH = 30
REVIEW_TITLE_MAX_LENGTH = 30
TEXT_MAX_LENGTH = 200
QUERY_MAX_LENGTH = 50


class LoginForm(forms.Form):
    template_name = "snippets/form.html"
    username = forms.CharField(
        label="Username",
        widget=forms.TextInput,
        required=True,
        # max_length=USERNAME_MAX_LENGTH,
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput,
        required=True,
        # max_length=PASSWORD_MAX_LENGTH,
    )


class RegistrationForm(forms.Form):
    template_name = "snippets/form.html"
    username = forms.CharField(
        label="Username",
        widget=forms.TextInput,
        required=True,
        max_length=USERNAME_MAX_LENGTH,
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput,
        required=True,
        max_length=PASSWORD_MAX_LENGTH,
        # validators=[validate_password]
    )
    password2 = forms.CharField(
        label="Repeat password",
        widget=forms.PasswordInput,
        required=True,
        max_length=PASSWORD_MAX_LENGTH,
    )


def all_tags():
    return {tag.id: tag.name for tag in Tag.objects.all()}


class RecipeForm(forms.Form):
    template_name = "snippets/form.html"
    title = forms.CharField(
        label="Title",
        widget=forms.TextInput,
        required=True,
        max_length=RECIPE_TITLE_MAX_LENGTH,
    )
    ingredients = forms.CharField(
        label="Ingredients",
        widget=forms.Textarea,
        required=True,
        max_length=TEXT_MAX_LENGTH,
    )
    instructions = forms.CharField(
        label="Instructions",
        widget=forms.Textarea,
        required=True,
        max_length=TEXT_MAX_LENGTH,
    )
    tags = forms.MultipleChoiceField(
        label="Tags",
        widget=forms.CheckboxSelectMultiple,
        choices=all_tags,
        required=False,
    )


class ReviewForm(forms.Form):
    template_name = "snippets/form.html"
    title = forms.CharField(
        label="Title",
        widget=forms.TextInput,
        required=True,
        max_length=REVIEW_TITLE_MAX_LENGTH,
    )
    content = forms.CharField(
        label="Content",
        widget=forms.Textarea,
        required=True,
        max_length=TEXT_MAX_LENGTH,
    )
    rating = forms.ChoiceField(
        label="Rating",
        widget=forms.RadioSelect,
        choices={1: "★", 2: "★★", 3: "★★★", 4: "★★★★", 5: "★★★★★"},
        required=True,
    )
