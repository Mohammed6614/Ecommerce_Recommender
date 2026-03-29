from models import db, User, Product, Rating

initial_products = [
    {
        'name': 'Smartphone X1',
        'description': 'Powerful smartphone with nano-edge display.',
        'price': 599.0,
        'image_url': 'https://images.unsplash.com/photo-1511707171634-5f897ff02aa9?auto=format&fit=crop&w=800&q=80'
    },
    {
        'name': 'Laptop Pro 15',
        'description': 'High-performance laptop for professionals.',
        'price': 1299.0,
        'image_url': 'https://images.unsplash.com/photo-1587829741301-dc798b83add3?auto=format&fit=crop&w=800&q=80'
    },
    {
        'name': 'Wireless Earbuds',
        'description': 'Noise-cancelling in-ear wireless earbuds.',
        'price': 149.0,
        'image_url': 'https://images.unsplash.com/photo-1606813903469-61dfedab9968?auto=format&fit=crop&w=800&q=80'
    },
    {
        'name': 'Smartwatch 3',
        'description': 'Activity tracker with health monitoring.',
        'price': 199.0,
        'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=800&q=80'
    },
    {
        'name': '4K Monitor',
        'description': 'Ultra-HD professional monitor.',
        'price': 349.0,
        'image_url': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=800&q=80'
    },
]


from sqlalchemy import text

def _ensure_image_url_column(engine):
    with engine.connect() as conn:
        res = conn.execute(text("PRAGMA table_info('product')")).fetchall()
        columns = [row[1] for row in res]  # second field is name
        if 'image_url' not in columns:
            conn.execute(text('ALTER TABLE product ADD COLUMN image_url VARCHAR(500)'))


def init_db(app):
    with app.app_context():
        db.create_all()
        _ensure_image_url_column(db.engine)
        if Product.query.count() == 0:
            for item in initial_products:
                product = Product(
                    name=item['name'],
                    description=item['description'],
                    price=item['price'],
                    image_url=item.get('image_url')
                )
                db.session.add(product)
            db.session.commit()

        # include sample users and ratings for recommendation demonstration
        if User.query.count() == 0:
            u1 = User(name='Alice', email='alice@example.com', password='password')
            u2 = User(name='Bob', email='bob@example.com', password='password')
            u3 = User(name='Charlie', email='charlie@example.com', password='password')
            db.session.add_all([u1, u2, u3])
            db.session.commit()

            sample_ratings = [
                (u1.id, 1, 5), (u1.id, 2, 3), (u1.id, 3, 4),
                (u2.id, 1, 4), (u2.id, 2, 2), (u2.id, 4, 5),
                (u3.id, 1, 2), (u3.id, 3, 5), (u3.id, 5, 4),
            ]
            for user_id, product_id, score in sample_ratings:
                r = Rating(user_id=user_id, product_id=product_id, rating=score)
                db.session.add(r)
            db.session.commit()
