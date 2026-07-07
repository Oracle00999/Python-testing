import os
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, jsonify, request

app = Flask(__name__)

def require_env(key):
    value = os.getenv(key)

    if not value:
        raise RuntimeError(f"missing required environment variable: {key}")

    return value


APP_NAME = require_env("APP_NAME")
API_KEY = require_env("API_KEY")
PYTHON_ENV = require_env("PYTHON_ENV")
RELEASE = require_env("RELEASE")
PORT = require_env("PORT")


def require_api_key(handler):
    @wraps(handler)
    def wrapper(*args, **kwargs):
        if not API_KEY:
            return jsonify({"error": "API_KEY is not configured"}), 500

        if request.headers.get("x-api-key") != API_KEY:
            return jsonify({"error": "Invalid or missing API key"}), 401

        return handler(*args, **kwargs)

    return wrapper


@app.get("/")
def root():
    return jsonify(
        {
            "app": APP_NAME,
            "release": RELEASE,
            "message": "Python API deployed through Portiq auto-detection (pushed)",
            "env": {
                "apiKeyConfigured": bool(API_KEY),
                "pythonEnv": PYTHON_ENV,
                "port": int(PORT),
            },
            "routes": [
                "GET /",
                "GET /health",
                "GET /secure",
                "POST /echo",
            ],
        }
    )


@app.get("/health")
def health():
    return jsonify(
        {
            "ok": True,
            "service": APP_NAME,
            "release": RELEASE,
            "checkedAt": datetime.now(timezone.utc).isoformat(),
        }
    )


@app.get("/secure")
@require_api_key
def secure():
    return jsonify(
        {
            "message": "Python protected route reached",
            "secretPreview": f"{API_KEY[:4]}..." if API_KEY else None,
        }
    )


@app.post("/echo")
@require_api_key
def echo():
    payload = request.get_json(silent=True) or {}

    return jsonify(
        {
            "app": APP_NAME,
            "received": payload,
            "release": RELEASE,
        }
    )
