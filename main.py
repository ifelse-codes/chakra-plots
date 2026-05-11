from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import os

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


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8000"))
    uvicorn.run(app, host="0.0.0.0", port=port)
