from collections import defaultdict
from math import sqrt
from models import Product, Rating
from flask import current_app


def _build_user_item_ratings():
    ratings = Rating.query.all()
    user_ratings = defaultdict(dict)
    for r in ratings:
        user_ratings[r.user_id][r.product_id] = r.rating
    return user_ratings


def _item_similarity(user_ratings):
    # item-item cosine similarity matrix
    item_users = defaultdict(dict)
    for u, items in user_ratings.items():
        for item, rating in items.items():
            item_users[item][u] = rating

    similarity = defaultdict(dict)
    for item1, users1 in item_users.items():
        for item2, users2 in item_users.items():
            if item1 == item2:
                continue
            common_users = set(users1.keys()) & set(users2.keys())
            if not common_users:
                continue
            num = sum(users1[u] * users2[u] for u in common_users)
            denom1 = sqrt(sum(users1[u] ** 2 for u in common_users))
            denom2 = sqrt(sum(users2[u] ** 2 for u in common_users))
            if denom1 == 0 or denom2 == 0:
                continue
            similarity[item1][item2] = num / (denom1 * denom2)
    return similarity


def recommend_for_user(user_id, top_n=5):
    user_ratings = _build_user_item_ratings()
    if user_id not in user_ratings:
        return []

    sim = _item_similarity(user_ratings)
    scores = defaultdict(float)
    sim_sums = defaultdict(float)

    user_items = user_ratings[user_id]
    for item, rating in user_items.items():
        for other_item, other_sim in sim.get(item, {}).items():
            if other_item in user_items:
                continue
            scores[other_item] += other_sim * rating
            sim_sums[other_item] += abs(other_sim)

    predictions = []
    for item, score in scores.items():
        if sim_sums[item] > 0:
            predictions.append((item, score / sim_sums[item]))

    predictions.sort(key=lambda x: x[1], reverse=True)
    recommended_ids = [item_id for item_id, _ in predictions[:top_n]]

    if not recommended_ids:
        # fallback: top rated products not yet rated by user
        rated_ids = set(user_items.keys())
        all_products = Product.query.order_by(Product.price).all()
        recommended = [p for p in all_products if p.id not in rated_ids][:top_n]
        return recommended

    return Product.query.filter(Product.id.in_(recommended_ids)).all()
