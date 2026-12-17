import os
import time
import json
from decimal import Decimal
from flask import Flask, jsonify, request
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import redis

app = Flask(__name__)
CORS(app, resources={r"/api/*": {"origins": "*"}})

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "db"),
    "port": int(os.getenv("DB_PORT", "3306")),
    "user": os.getenv("DB_USER", "shopeasy"),
    "password": os.getenv("DB_PASSWORD", "change-this-password"),
    "database": os.getenv("DB_NAME", "shopeasy"),
}
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

def get_redis():
    return redis.Redis.from_url(REDIS_URL, decode_responses=True, socket_connect_timeout=2)

def get_db():
    return mysql.connector.connect(**DB_CONFIG)

def wait_for_dependencies():
    for attempt in range(30):
        try:
            conn = get_db()
            conn.close()
            get_redis().ping()
            return
        except Exception as exc:
            print(f"Waiting for dependencies ({attempt + 1}/30): {exc}", flush=True)
            time.sleep(2)
    print("Dependencies did not become ready; app will retry on requests.", flush=True)

def seed_products():
    products = [
        (1, "Studio Wireless Headphones", "Tech", 3499, 4999, 4.8, "Immersive sound and all-day comfort.", "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=900"),
        (2, "Everyday Runner Sneakers", "Style", 2899, 3999, 4.7, "A versatile everyday pair with a cushioned feel.", "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=900"),
        (3, "Minimal Analog Watch", "Accessories", 4299, 5999, 4.9, "Timeless design made for everyday wear.", "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=900"),
        (4, "Commuter Daypack", "Accessories", 1999, 2799, 4.6, "Smart storage for wherever the day goes.", "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=900"),
        (5, "Weekend Sunglasses", "Style", 1499, 2199, 4.8, "A modern frame with classic appeal.", "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=900"),
        (6, "Creator Compact Camera", "Tech", 18999, 22999, 4.9, "Capture everyday inspiration in crisp detail.", "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=900")
    ]
    conn = get_db()
    cur = conn.cursor()
    cur.execute("""CREATE TABLE IF NOT EXISTS products (
        id INT PRIMARY KEY, name VARCHAR(160) NOT NULL, category VARCHAR(80) NOT NULL,
        price DECIMAL(10,2) NOT NULL, compare_at DECIMAL(10,2) NOT NULL DEFAULT 0,
        rating DECIMAL(2,1) NOT NULL DEFAULT 4.5, description VARCHAR(500),
        image_url VARCHAR(500), created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )""")
    cur.executemany("""INSERT INTO products
        (id,name,category,price,compare_at,rating,description,image_url)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
        ON DUPLICATE KEY UPDATE name=VALUES(name), category=VALUES(category),
        price=VALUES(price), compare_at=VALUES(compare_at), rating=VALUES(rating),
        description=VALUES(description), image_url=VALUES(image_url)""", products)
    conn.commit()
    cur.close()
    conn.close()

def serialize(row):
    return {
        "id": row[0], "name": row[1], "category": row[2],
        "price": float(row[3]), "compare_at": float(row[4]),
        "rating": float(row[5]), "description": row[6], "image_url": row[7]
    }

@app.get("/api/health")
def health():
    checks = {"api": "ok"}
    try:
        get_db().close()
        checks["mysql"] = "ok"
    except Exception:
        checks["mysql"] = "unavailable"
    try:
        get_redis().ping()
        checks["redis"] = "ok"
    except Exception:
        checks["redis"] = "unavailable"
    status = 200 if checks.get("mysql") == "ok" and checks.get("redis") == "ok" else 503
    return jsonify(checks), status

@app.get("/api/products")
def products():
    cache = None
    try:
        cache = get_redis()
        cached = cache.get("products:all")
        if cached:
            return jsonify({"products": json.loads(cached), "source": "redis-cache"})
    except Exception:
        pass
    try:
        conn = get_db()
        cur = conn.cursor()
        cur.execute("SELECT id,name,category,price,compare_at,rating,description,image_url FROM products ORDER BY id")
        result = [serialize(row) for row in cur.fetchall()]
        cur.close()
        conn.close()
        if cache:
            try:
                cache.setex("products:all", 60, json.dumps(result))
            except Exception:
                pass
        return jsonify({"products": result, "source": "mysql"})
    except Error as exc:
        app.logger.exception("Could not load products")
        return jsonify({"error": "Product catalogue is temporarily unavailable", "detail": str(exc)}), 503

@app.post("/api/cache/clear")
def clear_cache():
    try:
        get_redis().delete("products:all")
        return jsonify({"message": "Product cache cleared"})
    except Exception:
        return jsonify({"error": "Cache unavailable"}), 503

@app.get("/api/")
def api_root():
    return jsonify({"service": "ShopEasy API", "endpoints": ["/api/health", "/api/products"]})

if __name__ == "__main__":
    wait_for_dependencies()
    seed_products()
    app.run(host="0.0.0.0", port=5000)
