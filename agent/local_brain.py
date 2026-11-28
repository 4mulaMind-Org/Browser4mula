import json
from ipaddress import ip_address
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen


def validate_web_url(url):
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError("Only complete HTTP or HTTPS URLs are allowed.")
    return url


def validate_service_url(value, name, token_name, api_token, require_token):
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        raise ValueError(f"{name} must be an HTTP or HTTPS URL.")
    try:
        is_loopback = ip_address(parsed.hostname).is_loopback
    except ValueError:
        is_loopback = parsed.hostname.lower() == "localhost"
    if require_token and len(api_token) < 32:
        raise ValueError(f"A 32-character {token_name} is required for {name}.")
    if is_loopback and parsed.scheme == "http":
        return value.rstrip("/")
    if parsed.scheme != "https":
        raise ValueError(f"{name} must use HTTPS when it is not loopback.")
    if len(api_token) < 32:
        raise ValueError(f"A 32-character {token_name} is required for remote {name}.")
    return value.rstrip("/")


def validate_query_api_url(value, api_token):
    return validate_service_url(
        value,
        "FOURMULAQUERY_API_URL",
        "FOURMULAQUERY_API_TOKEN",
        api_token,
        require_token=True,
    )


def validate_nlp_server_url(value, api_token):
    return validate_service_url(
        value,
        "NLP_SERVER_URL",
        "NLP_SERVER_API_TOKEN",
        api_token,
        require_token=False,
    )


def loopback_http_url(value, name):
    parsed = urlparse(value)
    if parsed.scheme != "http" or not parsed.hostname:
        raise ValueError(f"{name} must be an HTTP loopback URL.")
    try:
        is_loopback = ip_address(parsed.hostname).is_loopback
    except ValueError:
        is_loopback = parsed.hostname.lower() == "localhost"
    if not is_loopback:
        raise ValueError(f"{name} must use a local loopback address.")
    return value.rstrip("/")


def read_only_database_query(translated):
    command = translated.get("command")
    if command == "ALL":
        return command, None
    if command != "SEARCH":
        raise ValueError(
            "Browser4mula database access is read-only; only SEARCH and ALL are allowed."
        )

    record_id = translated.get("id")
    if isinstance(record_id, bool) or not isinstance(record_id, int) or record_id < 0:
        raise ValueError("The model did not return a valid record ID.")
    return command, record_id


def parse_agent_decision(payload):
    if not isinstance(payload, dict) or not isinstance(payload.get("message"), dict):
        raise ValueError("Ollama returned an invalid chat response.")

    message = payload["message"]
    content = message.get("content", "")
    if not isinstance(content, str):
        raise ValueError("Ollama returned an invalid message shape.")

    try:
        decision = json.loads(content)
    except json.JSONDecodeError as exc:
        raise ValueError("Ollama returned invalid JSON for its next action.") from exc

    if not isinstance(decision, dict):
        raise ValueError("Ollama returned an invalid action object.")
    if decision.get("action") == "final" and isinstance(decision.get("content"), str):
        return decision
    if (
        decision.get("action") == "tool_call"
        and isinstance(decision.get("name"), str)
        and isinstance(decision.get("arguments"), dict)
    ):
        return decision
    raise ValueError("Ollama returned an unsupported action shape.")


class OllamaClient:
    def __init__(self, base_url, model, timeout=120):
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def chat(self, messages):
        body = json.dumps({
            "model": self.model,
            "messages": messages,
            "stream": False,
            "format": "json",
        }).encode("utf-8")
        request = Request(
            f"{self.base_url}/api/chat",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                payload = json.loads(response.read().decode("utf-8"))
        except HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="replace")
            raise RuntimeError(
                f"Ollama returned HTTP {exc.code}: {detail or exc.reason}"
            ) from exc
        except URLError as exc:
            raise RuntimeError(f"Could not reach the local Ollama service: {exc}") from exc
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise RuntimeError("Ollama returned invalid JSON.") from exc

        return parse_agent_decision(payload)
