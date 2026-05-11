from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse
import os
import random
import string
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


FIRST_NAMES = ["Alice", "Bob", "Carol", "Dave", "Eve", "Frank", "Grace", "Hank", "Iris", "Jack"]
LAST_NAMES = ["Smith", "Jones", "Patel", "Kim", "Müller", "Santos", "Nakamura", "Okafor", "Leroy", "Chen"]
DOMAINS = ["example.com", "testmail.io", "devnull.net", "fakeuser.org", "chakra.dev"]
ROLES = ["admin", "editor", "viewer", "developer", "analyst"]


def _random_password(length: int = 16) -> str:
    chars = string.ascii_letters + string.digits + "!@#$%^&*"
    return "".join(random.choices(chars, k=length))


def _make_login() -> dict:
    first = random.choice(FIRST_NAMES)
    last = random.choice(LAST_NAMES)
    username = f"{first.lower()}.{last.lower()}{random.randint(1, 999)}"
    domain = random.choice(DOMAINS)
    return {
        "id": str(uuid.uuid4()),
        "username": username,
        "email": f"{username}@{domain}",
        "full_name": f"{first} {last}",
        "role": random.choice(ROLES),
        "password_hash": f"$2b$12${''.join(random.choices(string.ascii_letters + string.digits, k=53))}",
        "temp_password": _random_password(),
        "active": random.choice([True, True, True, False]),
        "created_at": datetime.now(timezone.utc).isoformat(),
        "last_login": None if random.random() < 0.2 else datetime.now(timezone.utc).isoformat(),
        "failed_attempts": random.randint(0, 3),
        "mfa_enabled": random.choice([True, False]),
    }


@app.get("/logins")
def logins(count: int = Query(default=5, ge=1, le=100)):
    return {
        "generated": count,
        "logins": [_make_login() for _ in range(count)],
    }


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
