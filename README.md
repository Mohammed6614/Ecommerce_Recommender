# E-commerce Platform with Recommendation System

A sample Flask-based e-commerce platform with a simple collaborative filtering recommendation system.

## Features

- Product browsing and detail pages
- User registration/login (simple session login)
- Rating products
- Personalized recommendations based on user ratings (item-based collaborative filtering)
- SQLite persistence

## Quick Start

1. Create virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Initialize database:

```bash
python -m database.init_db
```

3. Start app:

```bash
python app.py
```

4. Open browser at `http://127.0.0.1:5000`
