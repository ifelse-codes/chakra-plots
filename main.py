from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
import os
import random
import uuid
from datetime import datetime, timezone

app = FastAPI(title="chakra-plots")

HTML = """<!DOCTYPE html>
<html>
<head>
  <title>chakra-plots</title>
  <style>
    body { font-family: sans-serif; max-width: 600px; margin: 80px auto; padding: 0 20px; }
    h1 { color: #6366f1; }
    .badge { display: inline-block; background: #6366f1; color: white; padding: 4px 12px; border-radius: 9999px; font-size: 14px; }
  </style>
</head>
<body>
  <h1>chakra-plots</h1>
  <p>Deployed by <strong>Chakra</strong> — zero YAML, zero Dockerfile.</p>
  <p><span class="badge">live</span></p>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def root():
    return HTML


@app.get("/healthz")
def healthz():
    return {"status": "ok", "service": "chakra-plots"}


@app.get("/env")
def env():
    return {
        "port": os.getenv("PORT", "8000"),
        "otel_endpoint": os.getenv("OTEL_EXPORTER_OTLP_ENDPOINT", "not-set"),
        "otel_service": os.getenv("OTEL_SERVICE_NAME", "not-set"),
    }


_CATEGORIES = ["Electronics", "Clothing", "Home & Kitchen", "Books", "Sports", "Beauty", "Toys", "Automotive"]
_BRANDS = ["Arco", "Nimbus", "Velo", "Kova", "Zeno", "Plix", "Drax", "Orion"]
_ADJECTIVES = ["Ultra", "Pro", "Lite", "Max", "Swift", "Pure", "Core", "Flex"]
_NOUNS = ["Boost", "Gear", "Wave", "Edge", "Spark", "Shield", "Link", "Pulse"]
_TAGS = ["sale", "new", "bestseller", "limited", "exclusive", "eco", "refurbished", "bundle"]


def _sku() -> str:
    return f"SKU-{random.randint(10000, 99999)}-{random.choice('ABCDEFGHIJKLMNOP')}"


def _rating() -> dict:
    score = round(random.uniform(2.5, 5.0), 1)
    return {"score": score, "count": random.randint(4, 4800), "stars": int(score)}


def _make_product() -> dict:
    brand = random.choice(_BRANDS)
    name = f"{random.choice(_ADJECTIVES)} {random.choice(_NOUNS)} {random.randint(100, 999)}"
    category = random.choice(_CATEGORIES)
    price = round(random.uniform(4.99, 499.99), 2)
    discount = random.choice([0, 0, 5, 10, 15, 20, 25, 30])
    final_price = round(price * (1 - discount / 100), 2) if discount else price
    stock = random.randint(0, 500)
    return {
        "id": str(uuid.uuid4()),
        "sku": _sku(),
        "name": f"{brand} {name}",
        "brand": brand,
        "category": category,
        "description": f"High-quality {name.lower()} from {brand}. Designed for everyday use in the {category.lower()} space.",
        "price": price,
        "discount_pct": discount,
        "final_price": final_price,
        "currency": "USD",
        "in_stock": stock > 0,
        "stock_qty": stock,
        "rating": _rating(),
        "tags": random.sample(_TAGS, k=random.randint(1, 3)),
        "images": [f"https://cdn.example.com/products/{uuid.uuid4()}.jpg" for _ in range(random.randint(1, 4))],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/catalog")
def catalog(
    count: int = Query(default=10, ge=1, le=100),
    category: str = Query(default=None),
    in_stock: bool = Query(default=None),
):
    products = [_make_product() for _ in range(count * 3)]
    if category:
        products = [p for p in products if p["category"].lower() == category.lower()]
    if in_stock is not None:
        products = [p for p in products if p["in_stock"] == in_stock]
    products = products[:count]
    return {
        "total": len(products),
        "filters": {"category": category, "in_stock": in_stock},
        "products": products,
    }


@app.get("/catalog/categories")
def categories():
    return {"categories": sorted(_CATEGORIES)}


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
