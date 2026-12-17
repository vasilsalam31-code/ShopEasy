
import os
import time
import json

from flask import Flask, jsonify
from flask_cors import CORS
import psycopg
from psycopg import Error
import redis

app = Flask(__name__)

CORS(app, resources={r"/api/*": {"origins": "*"}})

# PostgreSQL configuration
DB_CONFIG = {
    "host": os.getenv("DB_HOST", "postgres"),
    "port": int(os.getenv("DB_PORT", "5432")),
    "user": os.getenv("DB_USER", "shopeasy"),
    "password": os.getenv("DB_PASSWORD", "change-this-password"),
    "dbname": os.getenv("DB_NAME", "shopeasy"),
}

# Redis configuration
REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")


def get_redis():
    return redis.Redis.from_url(
        REDIS_URL,
        decode_responses=True,
        socket_connect_timeout=2
    )


def get_db():
    return psycopg.connect(**DB_CONFIG)


# Wait for PostgreSQL and Redis
def wait_for_dependencies():
    for attempt in range(30):
        try:
            conn = get_db()
            conn.close()

            get_redis().ping()

            print("PostgreSQL and Redis are ready!", flush=True)
            return True

        except Exception as exc:
            print(
                f"Waiting for dependencies ({attempt + 1}/30): {exc}",
                flush=True
            )
            time.sleep(2)

    raise RuntimeError("Database or Redis did not become ready")


# Create products table and insert sample products
def seed_products():
    products = [
        (1, "Studio Wireless Headphones", "Tech", 3499, 4999, 4.8,
         "Immersive sound and all-day comfort.",
         "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=900"),

        (2, "Everyday Runner Sneakers", "Style", 2899, 3999, 4.7,
         "A versatile everyday pair with a cushioned feel.",
         "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=900"),

        (3, "Minimal Analog Watch", "Accessories", 4299, 5999, 4.9,
         "Timeless design made for everyday wear.",
         "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=900"),

        (4, "Commuter Daypack", "Accessories", 1999, 2799, 4.6,
         "Smart storage for wherever the day goes.",
         "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=900"),

        (5, "Weekend Sunglasses", "Style", 1499, 2199, 4.8,
         "A modern frame with classic appeal.",
         "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=900"),

        (6, "Creator Compact Camera", "Tech", 18999, 22999, 4.9,
         "Capture everyday inspiration in crisp detail.",
         "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?w=900")
    ]

    with get_db() as conn:
        with conn.cursor() as cur:

            # Prevent simultaneous database initialization
            cur.execute(
                "SELECT pg_advisory_xact_lock(123456789)"
            )

            cur.execute("""
                CREATE TABLE IF NOT EXISTS products (
                    id INTEGER PRIMARY KEY,
                    name VARCHAR(160) NOT NULL,
                    category VARCHAR(80) NOT NULL,
                    price DECIMAL(10,2) NOT NULL,
                    compare_at DECIMAL(10,2) NOT NULL DEFAULT 0,
                    rating DECIMAL(2,1) NOT NULL DEFAULT 4.5,
                    description VARCHAR(500),
                    image_url VARCHAR(500),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            cur.executemany("""
                INSERT INTO products
                (id, name, category, price, compare_at,
                 rating, description, image_url)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)

                ON CONFLICT (id) DO UPDATE SET
                    name = EXCLUDED.name,
                    category = EXCLUDED.category,
                    price = EXCLUDED.price,
                    compare_at = EXCLUDED.compare_at,
                    rating = EXCLUDED.rating,
                    description = EXCLUDED.description,
                    image_url = EXCLUDED.image_url
            """, products)

    print("Products table initialized successfully!", flush=True)


# Health check
@app.get("/api/health")
def health():
    checks = {"api": "ok"}

    try:
        conn = get_db()
        conn.close()
        checks["postgres"] = "ok"

    except Exception:
        checks["postgres"] = "unavailable"

    try:
        get_redis().ping()
        checks["redis"] = "ok"

    except Exception:
        checks["redis"] = "unavailable"

    status = (
        200
        if checks["postgres"] == "ok" and checks["redis"] == "ok"
        else 503
    )

    return jsonify(checks), status


# Get all products
@app.get("/api/products")
def products():
    cache = None

    try:
        cache = get_redis()
        cached = cache.get("products:all")

        if cached:
            return jsonify({
                "products": json.loads(cached),
                "source": "redis-cache"
            })

    except Exception:
        pass

    try:
        with get_db() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    SELECT id, name, category, price,
                           compare_at, rating, description, image_url
                    FROM products
                    ORDER BY id
                """)

                rows = cur.fetchall()

                result = [
                    {
                        "id": row[0],
                        "name": row[1],
                        "category": row[2],
                        "price": float(row[3]),
                        "compare_at": float(row[4]),
                        "rating": float(row[5]),
                        "description": row[6],
                        "image_url": row[7]
                    }
                    for row in rows
                ]

        if cache:
            try:
                cache.setex(
                    "products:all",
                    60,
                    json.dumps(result)
                )
            except Exception:
                pass

        return jsonify({
            "products": result,
            "source": "postgres"
        })

    except Error:
        app.logger.exception("Could not load products")

        return jsonify({
            "error": "Product catalogue is temporarily unavailable"
        }), 503


# Clear Redis cache
@app.post("/api/cache/clear")
def clear_cache():
    try:
        get_redis().delete("products:all")

        return jsonify({
            "message": "Product cache cleared"
        })

    except Exception:
        return jsonify({
            "error": "Cache unavailable"
        }), 503


# API information
@app.get("/api/")
def api_root():
    return jsonify({
        "service": "ShopEasy API",
        "database": "PostgreSQL",
        "cache": "Redis",
        "endpoints": [
            "/api/health",
            "/api/products"
        ]
    })


# Initialize database when the application starts.
wait_for_dependencies()
seed_products()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
