import json
import random

from django.conf import settings
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.db import transaction

from apps.cocktail.models import Recipe, Review, Tag

USERS = ["Alice", "Bob", "Charlie", "Diane"]
TAGS = ["Bitter", "Non-alcoholic", "Sweet", "Salty", "Sour", "Spicy", "Warm"]


class Command(BaseCommand):
    help = "Initializes the application with seed data"

    def handle(self, *args, **options):
        recipes_path = settings.BASE_DIR / "seed_recipes.json"
        reviews_path = settings.BASE_DIR / "seed_reviews.json"

        with recipes_path.open(encoding="utf-8") as recipes_file:
            recipes_data = json.load(recipes_file)
        with reviews_path.open(encoding="utf-8") as reviews_file:
            reviews_data = json.load(reviews_file)

        reviews_by_category = {
            "good": [review for review in reviews_data if review["rating"] in (4, 5)],
            "average": [
                review for review in reviews_data if review["rating"] in (2, 3, 4)
            ],
            "bad": [review for review in reviews_data if review["rating"] in (1, 2)],
        }

        with transaction.atomic():
            self.stdout.write("Deleting existing data...")
            Review.objects.all().delete()
            Recipe.objects.all().delete()
            Tag.objects.all().delete()
            User.objects.all().delete()
            self.stdout.write("Done!")

            self.stdout.write("Inserting tags...")
            tags = [Tag.objects.create(name=name) for name in TAGS]
            self.stdout.write("Done!")

            self.stdout.write("Inserting users...")
            users = [
                User.objects.create_user(username=username, password=username)
                for username in USERS
            ]
            self.stdout.write("Done!")

            self.stdout.write("Inserting recipes...")
            recipes_and_owners = []
            for recipe_data in recipes_data:
                owner = random.choice(users)
                recipe = Recipe.objects.create(
                    user=owner,
                    title=recipe_data["title"],
                    ingredients="\n".join(recipe_data["ingredients"]),
                    instructions="\n".join(recipe_data["instructions"]),
                )
                recipe.tags.set(random.sample(tags, k=random.randint(0, len(tags))))
                recipes_and_owners.append((recipe, owner))
            self.stdout.write("Done!")

            self.stdout.write("Inserting reviews...")
            for recipe, owner in recipes_and_owners:
                reviewers = [user for user in users if user != owner]
                category = random.choice(("good", "average", "bad"))
                selected_reviews = random.sample(
                    reviews_by_category[category], k=len(reviewers)
                )
                for reviewer, review_data in zip(reviewers, selected_reviews):
                    Review.objects.create(
                        user=reviewer,
                        recipe=recipe,
                        title=review_data["title"],
                        content="\n".join(review_data["content"]),
                        rating=review_data["rating"],
                    )
            self.stdout.write("Done!")

        self.stdout.write(self.style.SUCCESS("Seed data created successfully."))
        