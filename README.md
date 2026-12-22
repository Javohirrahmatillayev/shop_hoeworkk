# Online shop

A Django shop with search, orders and reviews, and an interface in Uzbek, English and Russian.

## Features

- Phone number login through a custom authentication backend
- Search, categories and sorting by price
- Orders: the server calculates the price, and the product row is locked so the last item cannot be sold twice
- Only people who bought a product can review it
- Only admins can add, edit or delete products
- Import and export of data in the Django admin

## Stack

Python 3.13, Django 5.2, PostgreSQL (SQLite for a quick start), django-import-export

## Run it locally

```bash
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env           # then set SECRET_KEY
python manage.py migrate
python manage.py runserver
```

Leave `DB_NAME` empty in `.env` to use SQLite. Fill in the `DB_*` values to use PostgreSQL.

## Tests

```bash
python manage.py test
```

## Credits

I wrote this project. Bug fixes and tests were added later with Claude Code.
