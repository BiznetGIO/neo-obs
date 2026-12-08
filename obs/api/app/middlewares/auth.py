import os
import hmac

from flask import request
from obs.api.app.helpers.rest import response


def _enabled():
    return os.environ.get("API_BASIC_AUTH_ENABLED", "false").lower() in (
        "1",
        "true",
        "yes",
    )


def basic_auth_guard():
    """Optional HTTP Basic Auth for every /api request.

    Controlled by environment variables:
        API_BASIC_AUTH_ENABLED  -- "true" to enable (default: disabled)
        API_BASIC_AUTH_USERNAME -- expected username
        API_BASIC_AUTH_PASSWORD -- expected password

    Returns None to let the request through, or a Response to stop it.
    """
    if not _enabled():
        return None

    # CORS preflight requests never carry credentials
    if request.method == "OPTIONS":
        return None

    username = os.environ.get("API_BASIC_AUTH_USERNAME", "")
    password = os.environ.get("API_BASIC_AUTH_PASSWORD", "")
    if not username or not password:
        # Fail closed: auth is on but no credentials are configured
        return response(500, "Basic auth enabled but credentials not configured")

    auth = request.authorization
    if (
        auth
        and hmac.compare_digest(auth.username or "", username)
        and hmac.compare_digest(auth.password or "", password)
    ):
        return None

    resp = response(401)
    resp.headers["WWW-Authenticate"] = 'Basic realm="obs-api"'
    return resp
