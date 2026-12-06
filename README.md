# Cocktail app

In this application, users can share their cocktail recipes.
Originally created for the course "Tietokannat ja web-ohjelmointi".
Converted to use Django framework for the "Introduction to Cyber Security: MOOC" course.

## Functionality

- User can create an account and log in to the application
- User can add, edit and remove cocktail recipes
  - Each recipe contains
    - a title
    - a list of ingredients
    - preparation instructions
- User can view a list of all recipes that have been created
- User can add one or more tags to recipes (e.g. sweet, warm, non-alcoholic)
- User can search recipes by a title
- User can add reviews to recipes from other users
  - The reviews are listed on the cocktail details page
  - A review includes a rating on a scale from 1 to 5
  - An average rating is shown on main list and on the cocktail details page
- There is a user page, which
  - shows how many recipes the user has created
  - contains a list of recipes the user has created
  - shows how many reviews the user has created
  - contains a list of reviews the user has created
- Latest recipes and reviews are highlighted on the home page

## Local development environment setup

Create and activate a new virtual environment

```
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies

```
pip install -r requirements.txt
```

The application requires a secret key for session management.
You can use the following script to generate a random key for development purposes:

```
export DJANGO_SECRET_KEY=`python3 -c 'import secrets;print(secrets.token_hex(16))'`
```

The debug flag also needs to be set to be able to serve static assets:
```
export DJANGO_DEBUG=1
```

The application requires a sqlite database. You can initialize it with the following commands:

```
python3 manage.py migrate
sqlite3 db.sqlite3 < init.sql
```

(Optional) Initialize the database with seed data
```
python3 manage.py seed
```

Run the application

```
python3 manage.py runserver
```
