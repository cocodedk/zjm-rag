"""Minimal stdlib client for decision models: every model goes through OpenRouter's Decisions API."""
import http.client
import json
import os
import urllib.error
import urllib.request

from .errors import ZjmError

URL = "https://openrouter.ai/api/alpha/decisions"


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise ZjmError(f"jev request redirected (HTTP {code}); refusing")


DEFAULT_MODELS = ("~perplexity/pplx-decider-latest", "~typesafe/jev-latest", "nace-ai/drex-max", "morph/reflex")
MAX_REQUEST_BYTES = 512 * 1024
MAX_RESPONSE_BYTES = 1024 * 1024


def _models():
    """The ordered model list: JEV_MODELS (comma-separated) when it names any model, else DEFAULT_MODELS."""
    names = tuple(n.strip() for n in os.environ.get("JEV_MODELS", "").split(",") if n.strip())
    return names or DEFAULT_MODELS


def post(payload, *, model=None, timeout=30):
    """Try the selected model and the rest of the list after it; a model not in the list gets one attempt."""
    listed = _models()
    selected = model or payload.get("model") or os.environ.get("JEV_MODEL") or listed[0]
    if not isinstance(selected, str) or not selected.strip():
        raise ZjmError("decision model must be a nonempty string")
    models = listed[listed.index(selected):] if selected in listed else (selected,)
    bodies = [json.dumps({**payload, "model": name}, allow_nan=False).encode() for name in models]
    if any(len(body) > MAX_REQUEST_BYTES for body in bodies):
        raise ZjmError("jev request exceeds 512 KiB; reduce evidence")
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        raise ZjmError("OPENROUTER_API_KEY is not set")
    for body in bodies:
        try:
            return _attempt(body, key, timeout)
        except ZjmError as error:
            failed = error
    raise failed


def _attempt(body, key, timeout):
    req = urllib.request.Request(URL, data=body, method="POST", headers={
        "Authorization": f"Bearer {key}", "Content-Type": "application/json"})
    try:
        with urllib.request.build_opener(_NoRedirect).open(req, timeout=timeout) as resp:
            body = resp.read(MAX_RESPONSE_BYTES + 1)
        if len(body) > MAX_RESPONSE_BYTES:
            raise ZjmError("jev response exceeds 1 MiB")
        result = json.loads(body)
    except urllib.error.HTTPError as e:
        e.close()
        raise ZjmError(f"jev request failed: HTTP {e.code}") from None
    except (urllib.error.URLError, OSError, http.client.HTTPException):
        raise ZjmError("jev connection failed or timed out") from None
    except ValueError:
        raise ZjmError("jev response is not JSON") from None
    if not isinstance(result, dict) or "error" in result:
        raise ZjmError("jev returned an error or a non-object response")
    return result
