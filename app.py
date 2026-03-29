from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from database.init_db import init_db
from models import db, User, Product, Rating
from recommendation import recommend_for_user

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///ecommerce.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'supersecretkey'

db.init_app(app)

with app.app_context():
    init_db(app)


@app.route('/')
def index():
    products = Product.query.all()
    user_id = session.get('user_id')
    recommendations = []
    if user_id:
        recommendations = recommend_for_user(user_id)
    return render_template('index.html', products=products, recommendations=recommendations)


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email, password=password).first()
        if user:
            session['user_id'] = user.id
            flash('Logged in successfully', 'success')
            return redirect(url_for('index'))
        flash('Invalid credentials', 'danger')
    return render_template('login.html')


@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Logged out', 'info')
    return redirect(url_for('index'))


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'warning')
            return redirect(url_for('register'))
        user = User(name=name, email=email, password=password)
        db.session.add(user)
        db.session.commit()
        session['user_id'] = user.id
        flash('Registration successful', 'success')
        return redirect(url_for('index'))
    return render_template('register.html')


@app.route('/product/<int:product_id>', methods=['GET', 'POST'])
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    user_id = session.get('user_id')
    if request.method == 'POST':
        if not user_id:
            flash('Login to rate products', 'warning')
            return redirect(url_for('login'))
        score = int(request.form['rating'])
        rating = Rating.query.filter_by(user_id=user_id, product_id=product_id).first()
        if not rating:
            rating = Rating(user_id=user_id, product_id=product_id, rating=score)
            db.session.add(rating)
        else:
            rating.rating = score
        db.session.commit()
        flash('Rating saved', 'success')
        return redirect(url_for('product_detail', product_id=product_id))

    current_rating = None
    if user_id:
        r = Rating.query.filter_by(user_id=user_id, product_id=product_id).first()
        current_rating = r.rating if r else None
    return render_template('product.html', product=product, current_rating=current_rating)


@app.route('/recommendations')
def recommendations():
    user_id = session.get('user_id')
    if not user_id:
        flash('Login to see recommendations', 'warning')
        return redirect(url_for('login'))
    recs = recommend_for_user(user_id)
    return render_template('recommendations.html', products=recs)


if __name__ == '__main__':
    app.run(debug=True)
